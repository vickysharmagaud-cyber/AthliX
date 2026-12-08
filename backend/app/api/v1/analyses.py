from fastapi import APIRouter, Depends, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os

from app.db.session import get_db
from app.core.exceptions import NotFoundError, ForbiddenError
from app.api.deps import get_current_user, require_roles
from app.models.user import User, UserRole
from app.models.video import Video
from app.models.analysis import AnalysisJob, Analysis
from app.schemas.analysis import AnalysisStatusOut
from app.schemas.coaching import CoachingResponse
from app.services import analysis_service, video_service, player_service, feedback_service, llm_feedback_service

router = APIRouter(prefix="/analyses", tags=["analyses"])


@router.post("/{video_id}/start", response_model=AnalysisStatusOut, status_code=202)
def start_analysis(
    video_id: int, background_tasks: BackgroundTasks,
    db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER)),
):
    """Re-trigger analysis for an already-uploaded video (upload already auto-starts one)."""
    video = video_service.get_video_or_404(db, video_id)
    player = player_service.get_player_by_user_id(db, user.id)
    if video.player_id != player.id:
        raise ForbiddenError("You do not have access to this video.")

    from app.models.analysis import AnalysisJob, JobStatus, JobStage
    job = AnalysisJob(video_id=video.id, status=JobStatus.QUEUED, current_stage=JobStage.UPLOADED, progress=0)
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(analysis_service.start_analysis_job, video.id)
    return AnalysisStatusOut(
        analysis_job_id=job.id, video_id=video.id, status=job.status.value,
        current_stage=job.current_stage.value, progress=job.progress,
    )


@router.get("/{analysis_id}")
def get_analysis(analysis_id: int, db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    return feedback_service.build_report(db, analysis_id)


@router.get("/{analysis_id}/status", response_model=AnalysisStatusOut)
def get_status(analysis_id: int, db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    """analysis_id here refers to the AnalysisJob id while processing is in flight."""
    job = db.get(AnalysisJob, analysis_id)
    if not job:
        # Maybe they already have the final Analysis id — report as completed.
        analysis = db.get(Analysis, analysis_id)
        if not analysis:
            raise NotFoundError("Analysis job not found.")
        return AnalysisStatusOut(
            analysis_job_id=analysis_id, video_id=analysis.video_id, status="COMPLETED",
            current_stage="COMPLETED", progress=100, analysis_id=analysis.id,
        )
    resolved_analysis_id = None
    if job.status.value == "COMPLETED":
        analysis = (
            db.query(Analysis)
            .filter(Analysis.video_id == job.video_id)
            .order_by(Analysis.id.desc())
            .first()
        )
        resolved_analysis_id = analysis.id if analysis else None
    return AnalysisStatusOut(
        analysis_job_id=job.id, video_id=job.video_id, status=job.status.value,
        current_stage=job.current_stage.value, progress=job.progress, error_message=job.error_message,
        analysis_id=resolved_analysis_id,
    )


@router.get("/{analysis_id}/report")
def get_report(analysis_id: int, db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    return feedback_service.build_report(db, analysis_id)


@router.get("/{analysis_id}/video")
def get_analysis_video(analysis_id: int, db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    analysis = db.get(Analysis, analysis_id)
    if not analysis:
        raise NotFoundError("Analysis not found.")
    video = db.get(Video, analysis.video_id)
    if not video:
        raise NotFoundError("Video record not found for this analysis.")
    path = video_service.get_video_path(video)
    if not os.path.exists(path):
        # Surface a clear, specific error instead of letting FileResponse raise
        # an unhandled low-level error that the global handler turns into a
        # generic 500 (which the frontend would otherwise show as "nothing").
        raise NotFoundError(
            f"The original video file is missing from storage ({path}). "
            f"It may have been moved or deleted after upload.",
            code="VIDEO_FILE_MISSING",
        )
    return FileResponse(path, media_type=video.mime_type, filename=video.original_filename)


@router.get("/{analysis_id}/coaching", response_model=CoachingResponse)
def get_coaching(analysis_id: int, db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    """AI coaching feedback state for an analysis. Read-only: never triggers an LLM call."""
    return llm_feedback_service.get_coaching_state(db, analysis_id)


@router.post("/{analysis_id}/coaching", response_model=CoachingResponse)
async def generate_coaching(analysis_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Generate Grok-powered coaching feedback (owner player / admin only).
    Idempotent: a completed analysis is only sent to the LLM once; later calls return the saved result."""
    return await llm_feedback_service.generate_coaching(db, analysis_id, user)
