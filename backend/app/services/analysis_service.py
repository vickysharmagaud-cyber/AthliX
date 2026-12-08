"""
Ties the pure app/ai/pipeline.py to the database and job-status lifecycle
(section 82, 12-13). Designed so `process_analysis_job` can later be handed
to a Celery worker unchanged — it only needs a video_id and a fresh DB session.
"""
import json
import traceback
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import NotFoundError, ModelUnavailableError, SchemaMismatchError, VideoError
from app.core.logging import logger
from app.db.session import SessionLocal
from app.models.analysis import (
    AnalysisJob, JobStatus, JobStage, Analysis, AnalysisFeature, FeatureGroup, AnalysisShap,
)
from app.models.video import Video
from app.models.drill import Drill, PlayerDrill
from app.models.model_version import ModelVersion
from app.ai.pipeline import run_full_pipeline
from app.services.video_service import get_video_path

FEATURE_GROUP_MAP = {
    "elbow": FeatureGroup.ANGLE, "knee": FeatureGroup.ANGLE, "hip": FeatureGroup.ANGLE,
    "shoulder": FeatureGroup.ANGLE, "trunk": FeatureGroup.ANGLE,
    "foot": FeatureGroup.FOOTWORK, "stride": FeatureGroup.FOOTWORK, "stance": FeatureGroup.FOOTWORK,
    "head": FeatureGroup.HEAD_STABILITY,
    "wrist": FeatureGroup.SWING, "swing": FeatureGroup.SWING, "hand": FeatureGroup.SWING, "peak_angular": FeatureGroup.SWING,
    "balance": FeatureGroup.BALANCE, "symmetry": FeatureGroup.BALANCE, "alignment": FeatureGroup.BALANCE, "ankle": FeatureGroup.BALANCE,
    "duration": FeatureGroup.TEMPORAL, "movement": FeatureGroup.TEMPORAL, "time": FeatureGroup.TEMPORAL,
}


def _guess_group(feature_name: str) -> FeatureGroup:
    for key, group in FEATURE_GROUP_MAP.items():
        if key in feature_name:
            return group
    return FeatureGroup.TEMPORAL


def start_analysis_job(video_id: int) -> None:
    """Entry point for FastAPI BackgroundTasks (section 12). Opens its OWN
    session — never reuses the request-scoped session (section 77)."""
    db = SessionLocal()
    try:
        _process(db, video_id)
    except Exception as e:  # noqa: BLE001 — top-level safety net, job row records the error
        logger.exception(f"Analysis job failed for video {video_id}: {e}")
        job = db.query(AnalysisJob).filter(AnalysisJob.video_id == video_id).order_by(AnalysisJob.id.desc()).first()
        if job:
            job.status = JobStatus.FAILED
            job.current_stage = JobStage.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.now(timezone.utc)
            db.commit()
    finally:
        db.close()


def _set_stage(db: Session, job: AnalysisJob, stage: JobStage, progress: int):
    job.current_stage = stage
    job.progress = progress
    db.commit()


def _process(db: Session, video_id: int) -> None:
    video = db.get(Video, video_id)
    if not video:
        raise NotFoundError("Video not found for analysis.")

    job = (
        db.query(AnalysisJob)
        .filter(AnalysisJob.video_id == video_id)
        .order_by(AnalysisJob.id.desc())
        .first()
    )
    if not job:
        raise NotFoundError("Analysis job not found.")

    job.status = JobStatus.PROCESSING
    job.started_at = datetime.now(timezone.utc)
    _set_stage(db, job, JobStage.VALIDATING, 5)

    video_path = get_video_path(video)

    _set_stage(db, job, JobStage.EXTRACTING_POSE, 20)
    _set_stage(db, job, JobStage.EXTRACTING_FEATURES, 40)
    _set_stage(db, job, JobStage.RUNNING_ML, 60)

    result = run_full_pipeline(video_path, fps_hint=video.fps or settings.TARGET_FPS)

    if not result.quality.sufficient:
        job.status = JobStatus.FAILED
        job.current_stage = JobStage.FAILED
        job.error_message = result.quality.reason or "INSUFFICIENT_POSE_DATA"
        job.completed_at = datetime.now(timezone.utc)
        db.commit()
        return

    _set_stage(db, job, JobStage.GENERATING_EXPLANATION, 75)
    _set_stage(db, job, JobStage.GENERATING_FEEDBACK, 85)

    analysis = Analysis(
        video_id=video.id,
        predicted_shot=result.shot_label,
        shot_confidence=result.shot_confidence,
        overall_score=result.scores.get("overall"),
        footwork_score=result.scores.get("footwork"),
        bat_swing_score=result.scores.get("bat_swing"),
        balance_score=result.scores.get("balance"),
        timing_score=result.scores.get("timing"),
        head_stability_score=result.scores.get("head_stability"),
        pose_quality_score=result.quality.pose_quality_score,
        rating=result.quality.reliability,
        is_demo=settings.ENABLE_DEMO_MODE or result.any_demo_model,
    )
    db.add(analysis)
    db.flush()

    for name, value in result.features.items():
        db.add(AnalysisFeature(
            analysis_id=analysis.id, feature_name=name, feature_value=float(value),
            feature_group=_guess_group(name), schema_version=settings.FEATURE_SCHEMA_VERSION,
        ))

    rank = 1
    for model_name, explanation in result.shap.items():
        for impact_list in (explanation.get("positive", []), explanation.get("negative", [])):
            for item in impact_list:
                db.add(AnalysisShap(
                    analysis_id=analysis.id, model_name=model_name, feature_name=item["feature"],
                    feature_value=item["value"], shap_value=item["shap_value"], impact=item["impact"], rank=rank,
                ))
                rank += 1

    _set_stage(db, job, JobStage.SAVING_RESULTS, 95)

    # Resolve rule-based drill name recommendations against the drills table.
    for rec in result.drill_recommendations:
        drill = db.query(Drill).filter(Drill.name == rec["name"], Drill.is_active.is_(True)).first()
        if drill:
            db.add(PlayerDrill(
                player_id=video.player_id, drill_id=drill.id, analysis_id=analysis.id, reason=rec["reason"],
            ))

    job.status = JobStatus.COMPLETED
    job.current_stage = JobStage.COMPLETED
    job.progress = 100
    job.completed_at = datetime.now(timezone.utc)
    db.commit()
