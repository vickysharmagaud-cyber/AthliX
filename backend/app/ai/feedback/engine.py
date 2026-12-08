"""
Feedback engine (section 40). Deterministic, rule-based mapping from scores/
SHAP contributors to known coaching guidance — NOT free-form LLM/XGBoost text.
"""
from dataclasses import dataclass

WEAKNESS_THRESHOLD = 65
STRENGTH_THRESHOLD = 80

# metric -> (weakness label, [drill name candidates])
DRILL_MAP = {
    "footwork": ("Footwork consistency", ["Cone Footwork Drill", "Forward Press Practice"]),
    "bat_swing": ("Bat swing alignment", ["Straight Bat Drill", "Shadow Swing Practice"]),
    "balance": ("Balance", ["Single-Leg Stability Drill", "Balance Board Drill"]),
    "timing": ("Shot timing", ["Ball Drop Timing Drill", "Reaction Ball Drill"]),
    "head_stability": ("Head stability", ["Head-Still Drill", "Mirror Alignment Drill"]),
}

STRENGTH_LABELS = {
    "footwork": "Consistent footwork",
    "bat_swing": "Good bat swing alignment",
    "balance": "Good balance",
    "timing": "Strong shot timing",
    "head_stability": "Stable head position",
}


@dataclass
class FeedbackResult:
    strengths: list[str]
    weaknesses: list[str]
    weak_metrics: list[str]  # metric keys below threshold, used for drill selection


def generate_feedback(scores: dict) -> FeedbackResult:
    """scores: {"footwork": .., "bat_swing": .., "balance": .., "timing": .., "head_stability": ..}
    Any None score is skipped (missing model = no claim made about that metric)."""
    strengths, weaknesses, weak_metrics = [], [], []

    for metric, value in scores.items():
        if value is None:
            continue
        if value >= STRENGTH_THRESHOLD and metric in STRENGTH_LABELS:
            strengths.append(STRENGTH_LABELS[metric])
        if value < WEAKNESS_THRESHOLD and metric in DRILL_MAP:
            weaknesses.append(DRILL_MAP[metric][0])
            weak_metrics.append(metric)

    if not strengths:
        strengths.append("No standout strengths identified yet — upload more analyses to build a trend.")
    if not weaknesses:
        weaknesses.append("No significant weaknesses detected in this analysis.")

    return FeedbackResult(strengths=strengths, weaknesses=weaknesses, weak_metrics=weak_metrics)


def recommend_drill_names(weak_metrics: list[str]) -> list[dict]:
    """Returns [{name, target_metric, reason}] — analysis_service resolves these
    against the `drills` table (so instructions/duration/etc. come from DB, not here)."""
    recs = []
    for metric in weak_metrics:
        if metric not in DRILL_MAP:
            continue
        label, drill_names = DRILL_MAP[metric]
        for drill_name in drill_names:
            recs.append({"name": drill_name, "target_metric": metric, "reason": f"Targets: {label}"})
    return recs
