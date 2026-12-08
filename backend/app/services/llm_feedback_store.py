"""
SQLAlchemy adapter used by CoachingEngine (see app/ai/llm/coaching_engine.py).

Read-only with respect to the existing analysis tables: it SELECTs scores/features/SHAP and only ever
writes to analysis_feedback. Scores are copied into the LLM snapshot, never recomputed or updated.
"""
import json
from datetime import datetime
from typing import Optional

from sqlalchemy import and_, or_, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.ai.feedback.engine import STRENGTH_LABELS, generate_feedback
from app.ai.llm.coaching_engine import FAILED, GENERATING, FeedbackRecord, utcnow
from app.models.analysis import Analysis, AnalysisFeature, AnalysisShap
from app.models.analysis_feedback import AnalysisFeedback
from app.models.player import Player
from app.models.video import Video

SCORE_FIELDS = {
    "overall": "overall_score", "footwork": "footwork_score", "bat_swing": "bat_swing_score",
    "balance": "balance_score", "timing": "timing_score", "head_stability": "head_stability_score",
}


class SqlAlchemyFeedbackStore:
    def __init__(self, db: Session, low_confidence_threshold: float = 0.55):
        self.db = db
        self.low_confidence_threshold = low_confidence_threshold

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _to_record(row: AnalysisFeedback) -> FeedbackRecord:
        feedback = None
        if row.feedback_json:
            try:
                parsed = json.loads(row.feedback_json)
                feedback = parsed if isinstance(parsed, dict) else None
            except ValueError:
                feedback = None
        return FeedbackRecord(
            analysis_id=row.analysis_id, status=row.status, source=row.source, feedback=feedback,
            llm_model=row.llm_model, error_code=row.error_code, error_message=row.error_message,
            attempts=row.attempts or 0, updated_at=row.updated_at, generated_at=row.generated_at)

    def _row(self, analysis_id: int) -> Optional[AnalysisFeedback]:
        # populate_existing: always see what other requests committed, never a stale identity-map copy
        return (self.db.query(AnalysisFeedback).populate_existing()
                .filter(AnalysisFeedback.analysis_id == analysis_id).first())

    # ------------------------------------------------------------------ FeedbackStore API
    def get(self, analysis_id: int) -> Optional[FeedbackRecord]:
        row = self._row(analysis_id)
        return self._to_record(row) if row else None

    def load_snapshot(self, analysis_id: int) -> dict:
        db = self.db
        analysis = db.get(Analysis, analysis_id)
        if analysis is None:
            raise LookupError(f"analysis {analysis_id} not found")

        scores = {name: getattr(analysis, col) for name, col in SCORE_FIELDS.items()}
        features = {f.feature_name: f.feature_value
                    for f in db.query(AnalysisFeature).filter(AnalysisFeature.analysis_id == analysis_id).all()}
        shap_rows = (db.query(AnalysisShap).filter(AnalysisShap.analysis_id == analysis_id)
                     .order_by(AnalysisShap.rank).all())
        shap = [{"model": r.model_name, "feature": r.feature_name, "value": r.feature_value,
                 "shap_value": r.shap_value, "impact": r.impact} for r in shap_rows]

        # Same deterministic rules the report already uses (thresholds live in app/ai/feedback/engine.py)
        fb = generate_feedback({k: v for k, v in scores.items() if k != "overall"})
        rule_strengths = [s for s in fb.strengths if s in STRENGTH_LABELS.values()]
        rule_weaknesses = list(fb.weaknesses) if fb.weak_metrics else []

        video = db.get(Video, analysis.video_id)
        player = db.get(Player, video.player_id) if video else None
        return {
            "analysis_id": analysis.id,
            "predicted_shot": analysis.predicted_shot, "shot_confidence": analysis.shot_confidence,
            "scores": scores, "reliability": analysis.rating, "pose_quality": analysis.pose_quality_score,
            "is_demo": bool(analysis.is_demo), "features": features, "shap": shap,
            "rule_strengths": rule_strengths, "rule_weaknesses": rule_weaknesses,
            "player_context": {"batting_style": player.batting_style if player else None,
                               "primary_role": player.primary_role if player else None},
            "low_confidence_threshold": self.low_confidence_threshold,
        }

    def try_claim(self, analysis_id: int, now: datetime, stale_before: datetime) -> Optional[FeedbackRecord]:
        """Atomically move FAILED / abandoned-GENERATING -> GENERATING, or create the row.
        Returns None if another request already holds the claim (or the feedback is READY)."""
        db = self.db
        stmt = (
            update(AnalysisFeedback)
            .where(AnalysisFeedback.analysis_id == analysis_id,
                   or_(AnalysisFeedback.status == FAILED,
                       and_(AnalysisFeedback.status == GENERATING, AnalysisFeedback.updated_at < stale_before)))
            .values(status=GENERATING, attempts=AnalysisFeedback.attempts + 1, error_code=None,
                    error_message=None, updated_at=now)
            .execution_options(synchronize_session=False)
        )
        result = db.execute(stmt)
        claimed = result.rowcount == 1
        db.commit()
        if claimed:
            return self.get(analysis_id)

        if db.query(AnalysisFeedback.id).filter(AnalysisFeedback.analysis_id == analysis_id).first():
            return None                                   # READY, or someone else is generating
        db.add(AnalysisFeedback(analysis_id=analysis_id, status=GENERATING, attempts=1,
                                created_at=now, updated_at=now))
        try:
            db.commit()
        except IntegrityError:                            # lost the insert race to a concurrent request
            db.rollback()
            return None
        return self.get(analysis_id)

    def save_result(self, analysis_id: int, *, status: str, source: Optional[str], feedback: Optional[dict],
                    llm_model: Optional[str], error_code: Optional[str], error_message: Optional[str],
                    input_hash: Optional[str], prompt_version: Optional[str]) -> FeedbackRecord:
        db = self.db
        row = self._row(analysis_id)
        creating = row is None
        now = utcnow()
        if creating:
            row = AnalysisFeedback(analysis_id=analysis_id, attempts=0, created_at=now)
            db.add(row)
        row.status = status
        row.source = source
        row.feedback_json = json.dumps(feedback, ensure_ascii=False) if feedback is not None else None
        row.llm_model = llm_model
        row.error_code = error_code
        row.error_message = error_message
        row.input_hash = input_hash
        row.prompt_version = prompt_version
        row.updated_at = now
        row.generated_at = now if status == "READY" else None
        try:
            db.commit()
        except IntegrityError:                            # concurrent insert of the same analysis
            db.rollback()
            existing = self._row(analysis_id)
            if existing is None:
                raise
            return self._to_record(existing)
        db.refresh(row)
        return self._to_record(row)
