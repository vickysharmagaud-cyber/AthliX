"""
Builds the compact, evidence-only payload sent to the LLM, plus the bookkeeping the
validator needs (which metric keys exist, which numbers are legitimate).

Input is a plain-dict *snapshot* of an already-completed analysis (see
app/services/llm_feedback_store.py::load_snapshot). Nothing here touches the DB, the
network, or the scoring engine's results — values are read, never recomputed.

Snapshot shape (all keys optional unless noted):
{
  "analysis_id": int,                                   # required
  "predicted_shot": str | None, "shot_confidence": float | None,
  "scores": {"overall":..., "footwork":..., "bat_swing":..., "balance":..., "timing":..., "head_stability":...},
  "reliability": "HIGH"|"MEDIUM"|"LOW"|None, "pose_quality": float | None, "is_demo": bool,
  "features": {feature_name: float},
  "shap": [{"model": str, "feature": str, "value": float, "shap_value": float, "impact": "positive"|"negative"}],
  "rule_strengths": [str], "rule_weaknesses": [str],    # from the deterministic feedback engine
  "player_context": {"batting_style": str|None, "primary_role": str|None},   # user-entered => whitelisted
  "low_confidence_threshold": float
}
"""
import math
from dataclasses import dataclass, field
from typing import Any, Optional

from app.ai.llm.catalog import (
    COMPONENT_SCORE_KEYS, CURATED_MEASUREMENT_KEYS, METRIC_CATALOG, SCORE_KEYS,
    band_for, label_for, score_key, unit_for,
)

DEFAULT_LOW_CONFIDENCE = 0.55
MAX_SHAP_PER_DIRECTION = 3
MAX_RULE_FINDINGS = 6

# User-entered profile text is untrusted (prompt-injection vector), so only values that map
# onto this whitelist are ever forwarded. Anything else is silently omitted.
_BATTING_STYLES = {
    "right hand": "right-handed", "right-hand": "right-handed", "right handed": "right-handed",
    "right-handed": "right-handed", "rhb": "right-handed", "right": "right-handed",
    "left hand": "left-handed", "left-hand": "left-handed", "left handed": "left-handed",
    "left-handed": "left-handed", "lhb": "left-handed", "left": "left-handed",
}
_ROLES = {
    "batsman": "batter", "batter": "batter", "batsmen": "batter",
    "bowler": "bowler",
    "all-rounder": "all-rounder", "all rounder": "all-rounder", "allrounder": "all-rounder",
    "wicketkeeper": "wicketkeeper", "wicket keeper": "wicketkeeper", "wicket-keeper": "wicketkeeper",
}


@dataclass
class EvidenceItem:
    key: str
    label: str
    value: Optional[float]
    unit: Optional[str]


@dataclass
class EvidencePayload:
    analysis_id: int
    public: dict                              # exactly what is sent to the LLM
    available: dict[str, EvidenceItem]        # every key the LLM may cite
    scores: dict[str, Optional[float]]        # short name -> value (None = unavailable)
    shot: dict                                # {label, confidence, reliable}
    reliability: Optional[str]
    is_demo: bool
    limitations: list[str]                    # deterministic, server-generated
    unavailable: list[str]                    # keys that must never be referenced
    allowed_numbers: set[str] = field(default_factory=set)
    sufficient: bool = False
    # measurement key -> {"raised", "lowered"}: how the models' predictions were influenced (SHAP)
    attention: dict[str, set[str]] = field(default_factory=dict)


# --------------------------------------------------------------------------- helpers
def _finite(v: Any) -> Optional[float]:
    if isinstance(v, bool) or v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _r(v: float, nd: int = 3) -> float:
    return round(v, nd)


def number_variants(value: float) -> set[str]:
    """All ways the model might legitimately write `value` (58.23 -> 58, 58.2, 58.23, 58.230...)."""
    out: set[str] = set()
    for nd in (0, 1, 2, 3):
        s = f"{round(abs(value), nd):.{nd}f}"
        out.add(s)
        if "." in s:
            out.add(s.rstrip("0").rstrip("."))
    return out


def normalise_context(ctx: Optional[dict]) -> dict:
    ctx = ctx or {}
    out: dict = {}
    style = _BATTING_STYLES.get(str(ctx.get("batting_style") or "").strip().lower())
    role = _ROLES.get(str(ctx.get("primary_role") or "").strip().lower())
    if style:
        out["batting_style"] = style
    if role:
        out["primary_role"] = role
    return out


# --------------------------------------------------------------------------- main builder
def build_evidence_payload(snapshot: dict) -> EvidencePayload:
    threshold = _finite(snapshot.get("low_confidence_threshold")) or DEFAULT_LOW_CONFIDENCE
    available: dict[str, EvidenceItem] = {}
    unavailable: list[str] = []
    allowed: set[str] = {"100", "65", "80", "0"}

    # ---- component scores (authoritative, from the Python scoring engine)
    raw_scores = snapshot.get("scores") or {}
    scores: dict[str, Optional[float]] = {}
    public_scores: list[dict] = []
    for name in ["overall"] + COMPONENT_SCORE_KEYS:
        value = _finite(raw_scores.get(name))
        scores[name] = value
        label, source, definition = SCORE_KEYS[name]
        key = score_key(name)
        if value is None:
            unavailable.append(key)
            continue
        available[key] = EvidenceItem(key, label, _r(value, 1), "out of 100")
        allowed |= number_variants(value)
        public_scores.append({
            "key": key, "label": label, "value": _r(value, 1), "band": band_for(value),
            "source": source, "definition": definition,
        })

    # ---- shot classification (never reinterpreted here)
    label = snapshot.get("predicted_shot") or None
    conf = _finite(snapshot.get("shot_confidence"))
    reliable = bool(label) and conf is not None and conf >= threshold
    shot = {"label": label if reliable else None, "confidence": _r(conf, 3) if conf is not None else None,
            "reliable": reliable}
    if conf is not None:
        allowed |= number_variants(conf * 100)
        allowed |= number_variants(conf)
    if reliable:
        shot_note = f"Predicted by the shot classifier with {round(conf * 100)}% confidence."
    elif conf is not None:
        shot_note = (f"The classifier's confidence ({round(conf * 100)}%) is below the reliability "
                     f"threshold ({round(threshold * 100)}%), so the shot type is UNCERTAIN. "
                     f"Do not name or assume a shot type.")
    else:
        shot_note = "Shot classification was not available for this analysis. Do not name or assume a shot type."

    # ---- measurements (curated + any feature the models paid attention to)
    features = {k: _finite(v) for k, v in (snapshot.get("features") or {}).items()}
    measurements: dict[str, dict] = {}

    def add_measurement(name: str) -> None:
        value = features.get(name)
        if value is None:
            if name in METRIC_CATALOG:
                unavailable.append(name)
            return
        info = METRIC_CATALOG.get(name)
        available[name] = EvidenceItem(name, label_for(name), _r(value), unit_for(name))
        allowed.update(number_variants(value))
        measurements[name] = {
            "key": name, "label": label_for(name), "value": _r(value), "unit": unit_for(name),
            "definition": info.description if info else "Input feature of a scoring model.",
        }

    for name in CURATED_MEASUREMENT_KEYS:
        add_measurement(name)

    # ---- what the models paid attention to (SHAP): explains the prediction, NOT a cause
    attention: list[dict] = []
    attention_dir: dict[str, set[str]] = {}
    seen_counts: dict[tuple, int] = {}
    for row in snapshot.get("shap") or []:
        model, feat = str(row.get("model") or ""), str(row.get("feature") or "")
        sv, fv = _finite(row.get("shap_value")), _finite(row.get("value"))
        impact = row.get("impact")
        if not model or not feat or sv is None or impact not in ("positive", "negative"):
            continue
        bucket = (model, impact)
        if seen_counts.get(bucket, 0) >= MAX_SHAP_PER_DIRECTION:
            continue
        seen_counts[bucket] = seen_counts.get(bucket, 0) + 1
        if feat not in available:
            if fv is not None:
                features.setdefault(feat, fv)
            add_measurement(feat)
        if feat not in available:      # no usable value -> cannot be evidence
            continue
        attention.append({
            "model": model, "feature": feat,
            "effect_on_prediction": "raised the predicted score" if impact == "positive" else "lowered the predicted score",
            "shap_value": _r(sv),
        })
        attention_dir.setdefault(feat, set()).add("raised" if impact == "positive" else "lowered")

    # ---- deterministic rule-engine findings (trusted, generated by app/ai/feedback/engine.py)
    rule = {
        "strengths": [str(s)[:160] for s in (snapshot.get("rule_strengths") or [])][:MAX_RULE_FINDINGS],
        "weaknesses": [str(s)[:160] for s in (snapshot.get("rule_weaknesses") or [])][:MAX_RULE_FINDINGS],
    }

    reliability = snapshot.get("reliability")
    pose_quality = _finite(snapshot.get("pose_quality"))
    if pose_quality is not None:
        allowed |= number_variants(pose_quality * 100)
        allowed |= number_variants(pose_quality)
    is_demo = bool(snapshot.get("is_demo"))

    # ---- server-generated limitations (never delegated to the LLM)
    limitations = [
        "AthliX estimates body pose from a single 2D camera. The bat, the ball, bat speed, ball speed "
        "and impact force are not measured.",
        "Scores are estimates from machine-learning models and formulas, not professional certification. "
        "This coaching text is AI-generated from those measurements and can be imperfect.",
    ]
    if is_demo:
        limitations.append("The scores come from a demo model trained on synthetic data rather than real "
                           "coach-labelled videos, so treat this feedback as an illustration only.")
    if reliability in ("LOW", "MEDIUM"):
        limitations.append(f"Pose tracking quality for this video was rated {str(reliability).lower()}; "
                           f"measurements may be less reliable.")
    missing = [SCORE_KEYS[n][0] for n in COMPONENT_SCORE_KEYS if scores.get(n) is None]
    if missing:
        limitations.append("These scores were not available for this analysis, so no feedback is given "
                           "for them: " + ", ".join(m.replace(" score", "") for m in missing) + ".")
    if not reliable:
        limitations.append("The shot type could not be identified with enough confidence, so no "
                           "shot-specific advice is given.")

    sufficient = any(scores.get(n) is not None for n in COMPONENT_SCORE_KEYS)

    player_context = normalise_context(snapshot.get("player_context"))
    public = {
        "analysis_id": snapshot.get("analysis_id"),
        "what_you_are_given": "Results already computed by AthliX's Python scoring engine for ONE batting video.",
        "capabilities": {
            "pose_landmarks_tracked": True, "bat_tracked": False, "ball_tracked": False,
            "bat_speed_or_force_measured": False, "camera": "single 2D camera",
        },
        "shot_classification": {**shot, "note": shot_note},
        "analysis_reliability": {"level": reliability, "pose_quality_0_to_1": pose_quality},
        "demo_model": is_demo,
        "scores": public_scores,
        "measurements": list(measurements.values()),
        "model_attention": attention,
        "rule_engine_findings": rule,
        "unavailable_metrics": [{"key": k, "label": label_for(k)} for k in dict.fromkeys(unavailable)],
        "evidence_keys": sorted(available),
        "player_context": player_context,
    }

    return EvidencePayload(
        analysis_id=int(snapshot.get("analysis_id") or 0), public=public, available=available,
        scores=scores, shot=shot, reliability=reliability, is_demo=is_demo, limitations=limitations,
        unavailable=list(dict.fromkeys(unavailable)), allowed_numbers=allowed, sufficient=sufficient,
        attention=attention_dir,
    )
