"""
Orchestrates: pose extraction -> quality check -> feature engineering ->
XGBoost inference -> SHAP -> feedback (section 82). Pure/DB-free by design
(section 102) so it can be unit tested and later moved to a Celery worker
without touching business logic in analysis_service.py.
"""
from dataclasses import dataclass, field
from typing import Optional

from app.core.config import settings
from app.core.exceptions import ModelUnavailableError, SchemaMismatchError
from app.core.logging import logger
from app.ai.pose.processor import extract_pose_sequence
from app.ai.pose.quality import assess_quality, QualityReport
from app.ai.features.pipeline import build_feature_vector, FEATURE_SCHEMA_VERSION_CURRENT
from app.ai.models.manager import model_manager
from app.ai.explainability.shap_explainer import explain_prediction
from app.ai.feedback.engine import generate_feedback, recommend_drill_names


@dataclass
class PipelineResult:
    quality: QualityReport
    features: dict = field(default_factory=dict)
    shot_label: Optional[str] = None
    shot_confidence: Optional[float] = None
    scores: dict = field(default_factory=dict)  # footwork/bat_swing/balance/timing/head_stability/overall
    shap: dict = field(default_factory=dict)  # per-model {positive: [...], negative: [...]}
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    drill_recommendations: list[dict] = field(default_factory=list)
    model_versions: dict = field(default_factory=dict)
    unavailable_models: list[str] = field(default_factory=list)
    any_demo_model: bool = False


HEAD_VARIATION_FOR_ZERO = 0.08   # torso lengths of head-offset variation that maps to a score of 0


def run_full_pipeline(video_path: str, fps_hint: float) -> PipelineResult:
    pose_sequence = extract_pose_sequence(video_path)
    total_sampled = max(len(pose_sequence), 1)
    quality = assess_quality(pose_sequence, total_sampled)

    if not quality.sufficient:
        logger.warning(f"Insufficient pose quality: {quality.reason}")
        return PipelineResult(quality=quality)

    effective_fps = min(fps_hint or settings.TARGET_FPS, settings.TARGET_FPS)
    features = build_feature_vector(pose_sequence, effective_fps)

    result = PipelineResult(quality=quality, features=features)

    # --- Shot classification ---
    if model_manager.is_available("shot_classifier"):
        try:
            label, confidence, _probs = model_manager.predict_classifier("shot_classifier", features)
            if confidence >= settings.LOW_CONFIDENCE_THRESHOLD:
                result.shot_label = label
                result.shot_confidence = confidence
            else:
                result.shot_label = None
                result.shot_confidence = confidence  # still reported, but not claimed reliable
            result.model_versions["shot_classifier"] = model_manager.get("shot_classifier").version
            result.any_demo_model = result.any_demo_model or model_manager.get("shot_classifier").is_demo
        except SchemaMismatchError:
            raise
    else:
        result.unavailable_models.append("shot_classifier")

    # --- Score regressors ---
    for metric, model_name in [
        ("footwork", "footwork"), ("bat_swing", "bat_swing"), ("balance", "balance"),
    ]:
        if model_manager.is_available(model_name):
            score = model_manager.predict_regressor(model_name, features)
            result.scores[metric] = score
            result.model_versions[model_name] = model_manager.get(model_name).version
            result.any_demo_model = result.any_demo_model or model_manager.get(model_name).is_demo

            model = model_manager.get(model_name)
            explanation = explain_prediction(model, features)
            result.shap[model_name] = explanation
        else:
            result.unavailable_models.append(model_name)
            result.scores[metric] = None

    # timing / head_stability: derived directly from temporal/balance features (no dedicated
    # model trained yet in v1) using a transparent, documented normalization rather than a
    # fabricated ML score.
    result.scores["timing"] = _derive_timing_score(features)
    result.scores["head_stability"] = _derive_head_stability_score(features)

    # --- Overall (weighted combination of whatever scores ARE available) ---
    result.scores["overall"] = _weighted_overall(result.scores)

    # --- Feedback / drills ---
    feedback = generate_feedback({
        "footwork": result.scores.get("footwork"),
        "bat_swing": result.scores.get("bat_swing"),
        "balance": result.scores.get("balance"),
        "timing": result.scores.get("timing"),
        "head_stability": result.scores.get("head_stability"),
    })
    result.strengths = feedback.strengths
    result.weaknesses = feedback.weaknesses
    result.drill_recommendations = recommend_drill_names(feedback.weak_metrics)

    return result


def _derive_timing_score(features: dict) -> float:
    """Transparent proxy: rewards a well-separated backswing/forward-swing split
    relative to total active duration. Documented as a proxy, clipped to 0-100."""
    active = features.get("active_shot_duration", 0.0)
    back = features.get("backswing_duration", 0.0)
    if active <= 0:
        return 50.0
    ratio = back / active
    ideal = 0.45
    score = 100 - min(100, abs(ratio - ideal) * 200)
    return float(max(0.0, min(100.0, score)))


def _derive_head_stability_score(features: dict) -> float:
    """Transparent proxy: how much the head's offset from the shoulder centre VARIED during the shot
    (std, in torso lengths). The mean offset is just neck length (~constant for everyone), so it is not
    used. 0 variation -> 100; variation of HEAD_VARIATION_FOR_ZERO torso lengths or more -> 0.
    This is a documented formula, not a coach-validated standard."""
    variation = features.get("head_displacement_std")
    if variation is None:
        return 50.0
    score = 100.0 * (1.0 - min(1.0, float(variation) / HEAD_VARIATION_FOR_ZERO))
    return float(max(0.0, min(100.0, score)))


def _weighted_overall(scores: dict) -> Optional[float]:
    weights = settings.score_weights
    total_weight = 0.0
    total = 0.0
    for metric, weight in weights.items():
        val = scores.get(metric)
        if val is not None:
            total += val * weight
            total_weight += weight
    if total_weight == 0:
        return None
    return round(total / total_weight, 2)
