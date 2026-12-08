"""
Reads a persisted Analysis and its related rows back into the API report
contract from spec section 68. Re-derives strengths/weaknesses/drill text at
read time using the same deterministic feedback engine used at analysis time,
so the UI text never drifts from the rule set in app/ai/feedback/engine.py.
"""
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.analysis import Analysis, AnalysisShap
from app.models.drill import PlayerDrill, Drill
from app.models.model_version import ModelVersion
from app.ai.feedback.engine import generate_feedback


def build_report(db: Session, analysis_id: int) -> dict:
    analysis = db.get(Analysis, analysis_id)
    if not analysis:
        raise NotFoundError("Analysis not found.")

    scores = {
        "footwork": analysis.footwork_score,
        "bat_swing": analysis.bat_swing_score,
        "balance": analysis.balance_score,
        "timing": analysis.timing_score,
        "head_stability": analysis.head_stability_score,
    }
    feedback = generate_feedback(scores)

    shap_rows = db.query(AnalysisShap).filter(AnalysisShap.analysis_id == analysis_id).order_by(AnalysisShap.rank).all()
    positive = [
        {"feature": r.feature_name, "value": r.feature_value, "shap_value": r.shap_value, "impact": r.impact}
        for r in shap_rows if r.impact == "positive"
    ][:5]
    negative = [
        {"feature": r.feature_name, "value": r.feature_value, "shap_value": r.shap_value, "impact": r.impact}
        for r in shap_rows if r.impact == "negative"
    ][:5]

    recs = []
    for pd in db.query(PlayerDrill).filter(PlayerDrill.analysis_id == analysis_id).all():
        drill = db.get(Drill, pd.drill_id)
        if drill:
            recs.append({
                "drill_id": drill.id, "name": drill.name, "reason": pd.reason,
                "target_feature": drill.target_feature, "difficulty": drill.difficulty.value,
                "duration_minutes": drill.duration_minutes,
            })

    model_version = None
    if analysis.model_version_id:
        mv = db.get(ModelVersion, analysis.model_version_id)
        model_version = mv.version if mv else None

    return {
        "analysis_id": analysis.id,
        "video_id": analysis.video_id,
        "status": "COMPLETED",
        "shot": {"label": analysis.predicted_shot, "confidence": analysis.shot_confidence},
        "scores": {
            "overall": analysis.overall_score,
            "footwork": analysis.footwork_score,
            "bat_swing": analysis.bat_swing_score,
            "balance": analysis.balance_score,
            "timing": analysis.timing_score,
            "head_stability": analysis.head_stability_score,
        },
        "quality": {"pose_quality": analysis.pose_quality_score, "analysis_reliability": analysis.rating},
        "strengths": feedback.strengths,
        "weaknesses": feedback.weaknesses,
        "shap": {"positive": positive, "negative": negative},
        "recommendations": recs,
        "model": {"version": model_version, "is_demo": analysis.is_demo},
        "created_at": analysis.created_at.isoformat(),
    }
