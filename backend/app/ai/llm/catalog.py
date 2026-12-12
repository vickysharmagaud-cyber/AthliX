"""
Metric catalog: the ONLY measurements the coaching LLM is allowed to talk about.

Descriptions state what a value *is by definition* (taken from the feature code in
app/ai/features/*). They deliberately do NOT state "good"/"bad" ranges: AthliX has no
coach-validated reference ranges, so the LLM must interpret measurements only through
the score bands and the model's own SHAP attention, never through invented thresholds.
"""
from dataclasses import dataclass
from typing import Optional

from app.ai.feedback.engine import STRENGTH_THRESHOLD, WEAKNESS_THRESHOLD

SHOT_TYPES = [
    "Cover Drive", "Straight Drive", "Defensive Shot", "Pull Shot", "Cut Shot", "Hook Shot",
]

# --- component scores (all come from the Python scoring engine) -------------------------
SCORE_KEYS = {
    "overall": ("Overall score", "weighted_combination",
                "Weighted combination of the component scores that were available."),
    "footwork": ("Footwork score", "ml_model_estimate",
                 "Model estimate (0-100) from foot and lower-body movement proxies."),
    "bat_swing": ("Bat swing score", "ml_model_estimate",
                  "Model estimate (0-100) from body-motion proxies of the swing. The bat itself is not tracked."),
    "balance": ("Balance score", "ml_model_estimate",
                "Model estimate (0-100) from head, hip, shoulder and knee stability proxies."),
    "timing": ("Timing score", "python_proxy_formula",
               "Formula (0-100) based on how the back-swing time compares with the whole active shot time."),
    "head_stability": ("Head stability score", "python_proxy_formula",
                       "Formula (0-100) based on how much the head's offset from the shoulder centre varied during the shot."),
}
COMPONENT_SCORE_KEYS = ["footwork", "bat_swing", "balance", "timing", "head_stability"]


def score_key(name: str) -> str:
    return f"score.{name}"


def band_for(value: Optional[float]) -> Optional[str]:
    """Same thresholds as the rule-based feedback engine, so the LLM never re-grades the player."""
    if value is None:
        return None
    if value >= STRENGTH_THRESHOLD:
        return "strong"
    if value < WEAKNESS_THRESHOLD:
        return "needs_work"
    return "developing"


# --- measured features -----------------------------------------------------------------
@dataclass(frozen=True)
class MetricInfo:
    label: str
    unit: str
    description: str


_TL = "torso lengths"  # distances are normalised by shoulder-centre -> hip-centre distance

METRIC_CATALOG: dict[str, MetricInfo] = {
    # footwork proxies
    "stride_length_mean": MetricInfo("Stride length proxy (average)", _TL,
        "Average vertical gap between the two foot landmarks, normalised by torso length. Depends on camera angle."),
    "stride_length_max": MetricInfo("Stride length proxy (largest)", _TL,
        "Largest vertical gap between the two foot landmarks during the shot, normalised by torso length."),
    "front_foot_displacement_mean": MetricInfo("Front-foot movement per frame", _TL,
        "Average movement of the left-foot landmark between sampled frames (treated as the front foot; may not suit left-handed batters)."),
    "front_foot_displacement_max": MetricInfo("Front-foot largest step", _TL,
        "Largest movement of the left-foot landmark between two sampled frames."),
    "back_foot_displacement_mean": MetricInfo("Back-foot movement per frame", _TL,
        "Average movement of the right-foot landmark between sampled frames."),
    "stance_width_mean": MetricInfo("Stance width proxy (average)", _TL,
        "Average distance between the two foot landmarks, normalised by torso length."),
    "initial_movement_time": MetricInfo("Time to first foot movement", "seconds",
        "Seconds before the left foot first moved noticeably; 0 means no clear first movement was detected."),
    # balance / head
    "head_displacement_mean": MetricInfo("Head offset from shoulders (average)", _TL,
        "Average distance from the nose to the shoulder centre; smaller means the head stayed closer to the shoulder centre."),
    "head_displacement_max": MetricInfo("Head offset from shoulders (largest)", _TL,
        "Largest distance from the nose to the shoulder centre during the shot."),
    "knee_symmetry_diff_mean": MetricInfo("Left/right knee angle difference (average)", "degrees",
        "Average absolute difference between the left and right knee angles; smaller means the knees were more alike."),
    "hip_alignment_mean": MetricInfo("Hip tilt (average)", _TL,
        "Average vertical offset between the two hip landmarks; smaller means more level hips."),
    "shoulder_alignment_mean": MetricInfo("Shoulder tilt (average)", _TL,
        "Average vertical offset between the two shoulder landmarks; smaller means more level shoulders."),
    "trunk_lean_mean": MetricInfo("Trunk lean from vertical (average)", "degrees",
        "Average angle between the torso line and vertical."),
    "ankle_stability_mean": MetricInfo("Ankle separation (average)", _TL,
        "Average distance between the two ankles, normalised by torso length."),
    # swing proxies (body motion only; bat not tracked)
    "elbow_angle_change_mean": MetricInfo("Elbow angle change per frame (average)", "degrees",
        "Average frame-to-frame change of the mean elbow angle."),
    "elbow_angle_change_max": MetricInfo("Elbow angle change per frame (largest)", "degrees",
        "Largest frame-to-frame change of the mean elbow angle."),
    "wrist_speed_mean": MetricInfo("Right-wrist speed (average)", f"{_TL}/second",
        "Average speed of the right-wrist landmark. This is hand movement, not bat speed."),
    "wrist_speed_max": MetricInfo("Right-wrist speed (peak)", f"{_TL}/second",
        "Peak speed of the right-wrist landmark. This is hand movement, not bat speed."),
    "shoulder_rotation_proxy_mean": MetricInfo("Shoulder turn proxy (average)", _TL,
        "Average shoulder-to-shoulder distance in the image, a rough proxy for shoulder turn."),
    "hand_displacement_mean": MetricInfo("Left-hand movement per frame", _TL,
        "Average movement of the left-wrist landmark between sampled frames."),
    "peak_angular_velocity": MetricInfo("Peak elbow angular velocity proxy", "degrees/second",
        "Largest per-frame elbow-angle change scaled to seconds."),
    "left_knee_angle_min": MetricInfo("Left knee smallest angle", "degrees",
        "Smallest left-knee angle during the shot; smaller means the knee bent more."),
    "right_knee_angle_min": MetricInfo("Right knee smallest angle", "degrees",
        "Smallest right-knee angle during the shot; smaller means the knee bent more."),
    # timing
    "movement_duration": MetricInfo("Clip movement duration", "seconds", "Length of the analysed clip."),
    "active_shot_duration": MetricInfo("Active shot duration", "seconds",
        "Length of the movement window the system treated as the shot."),
    "backswing_duration": MetricInfo("Back-swing phase duration", "seconds",
        "Time from the start of the active window to the fastest wrist movement."),
    "forward_swing_duration": MetricInfo("Forward-swing phase duration", "seconds",
        "Remaining active-window time after the fastest wrist movement."),
    "follow_through_duration": MetricInfo("Follow-through phase duration", "seconds",
        "Estimated time of the follow-through after the forward swing."),
    "swing_duration": MetricInfo("Swing duration", "seconds", "Length of the active shot window."),
}

# Every metric the model may be told about, grouped for the payload.
CURATED_MEASUREMENT_KEYS = list(METRIC_CATALOG.keys())


def pretty_name(feature_name: str) -> str:
    return feature_name.replace("_", " ").strip().capitalize()


def label_for(key: str) -> str:
    """Human label for any evidence key (score.* / catalogued feature / other model feature)."""
    if key.startswith("score."):
        name = key.split(".", 1)[1]
        return SCORE_KEYS.get(name, (pretty_name(name),))[0]
    info = METRIC_CATALOG.get(key)
    return info.label if info else pretty_name(key)


def unit_for(key: str) -> Optional[str]:
    if key.startswith("score."):
        return "out of 100"
    info = METRIC_CATALOG.get(key)
    return info.unit if info else None
