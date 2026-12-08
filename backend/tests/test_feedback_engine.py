"""Feedback engine tests (section 88): weakness/strength thresholds, drill mapping."""
from app.ai.feedback.engine import generate_feedback, recommend_drill_names, WEAKNESS_THRESHOLD, STRENGTH_THRESHOLD


def test_low_footwork_score_flags_weakness():
    result = generate_feedback({"footwork": 58, "bat_swing": None, "balance": None, "timing": None, "head_stability": None})
    assert "footwork" in result.weak_metrics
    assert any("footwork" in w.lower() or "Footwork" in w for w in result.weaknesses)


def test_high_score_flags_strength():
    result = generate_feedback({"footwork": 90, "bat_swing": None, "balance": None, "timing": None, "head_stability": None})
    assert result.weak_metrics == []
    assert any("footwork" in s.lower() for s in result.strengths)


def test_missing_scores_are_skipped_not_penalized():
    result = generate_feedback({"footwork": None, "bat_swing": None, "balance": None, "timing": None, "head_stability": None})
    assert result.weak_metrics == []


def test_drill_recommendations_map_to_weak_metrics():
    recs = recommend_drill_names(["footwork", "balance"])
    names = {r["name"] for r in recs}
    assert "Cone Footwork Drill" in names
    assert "Single-Leg Stability Drill" in names
