"""
Validation of the raw LLM answer.

Two layers:
  1. STRUCTURE  - must be a JSON object matching the declared schema (see prompt.build_output_schema).
                  Malformed => LLMError("LLM_BAD_RESPONSE"). Nothing is "repaired" by guessing.
  2. GROUNDING  - every claim must be backed by the evidence payload. Items that cite unknown or
                  unavailable metrics, quote numbers that are not in the data, make bat/ball/force
                  claims, name the wrong shot, or lack directional support are DROPPED (and counted).
                  If nothing evidence-backed survives => LLMError("LLM_EMPTY_RESPONSE").

The returned dict is the final, frontend-facing feedback object. It never contains numeric scores of
its own: scores always come from the Python scoring engine.
"""
import json
import re
from dataclasses import dataclass, field
from typing import Any, Optional

from app.ai.llm.catalog import SHOT_TYPES, label_for
from app.ai.llm.errors import LLMError
from app.ai.llm.evidence import EvidencePayload

DISCLAIMER = ("AI-generated coaching text based on AthliX's measurements. Scores come from AthliX's analysis "
              "engine, are estimates rather than professional certification, and should not be the only basis "
              "for selection decisions.")

MAX_LEN = {"title": 100, "explanation": 420, "summary": 700, "shot": 360, "note": 300, "drill_name": 80,
           "purpose": 260, "step": 240, "reps": 90, "limitation": 260}
MAX_ITEMS = {"strengths": 4, "improvements": 4, "notes": 5, "drills": 3, "steps": 6, "limitations": 2, "evidence": 4}
MAX_RAW_ITEMS = 8   # never even look at more than this many raw items per list

SUPPORTIVE_MIN_SCORE = 65.0      # strengths need a score at/above the rule engine's weakness threshold
IMPROVEMENT_MAX_SCORE = 80.0     # improvements need a score below the rule engine's strength threshold

_REQUIRED = {
    "shot_explanation": str, "strengths": list, "improvements": list, "measurement_notes": list,
    "drills": list, "limitations": list, "coaching_summary": str,
}

# Claims about things AthliX does not measure. Applied to claims about the player (not to drill instructions).
_BANNED_CLAIMS = [re.compile(p, re.I) for p in (
    r"\bbat[\s-]*(speed|path|angle|face|lift|tracking|position|swing speed)\b",
    r"\bball[\s-]*(speed|contact|tracking|flight|trajectory|line|length|swing|pace)\b",
    r"\b(point|moment) of (contact|impact)\b",
    r"\bimpact (force|point|moment|speed)\b",
    r"\bground[\s-]*reaction\b",
    r"\b\d+(?:\.\d+)?\s*(mph|km/h|kmph|kph|m/s)\b",
)]

_NUM_RE = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?![\w])")
_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_TAG_RE = re.compile(r"<[^>]{0,200}>")
_URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.I)
_WS_RE = re.compile(r"\s+")
_FENCE_RE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.S | re.I)


@dataclass
class ValidationReport:
    dropped: list[str] = field(default_factory=list)       # e.g. "strength:unknown_metric"

    def drop(self, reason: str) -> None:
        self.dropped.append(reason)


# --------------------------------------------------------------------------- parsing
def parse_llm_json(text: Any) -> dict:
    if not isinstance(text, str) or not text.strip():
        raise LLMError("LLM_BAD_RESPONSE", "empty model output")
    body = text.strip()
    m = _FENCE_RE.match(body)
    if m:
        body = m.group(1)
    try:
        obj = json.loads(body)
    except json.JSONDecodeError:
        start, end = body.find("{"), body.rfind("}")
        if start == -1 or end <= start:
            raise LLMError("LLM_BAD_RESPONSE", "output is not JSON")
        try:
            obj = json.loads(body[start:end + 1])
        except json.JSONDecodeError:
            raise LLMError("LLM_BAD_RESPONSE", "output is not valid JSON")
    if not isinstance(obj, dict):
        raise LLMError("LLM_BAD_RESPONSE", "top-level JSON value is not an object")
    return obj


# --------------------------------------------------------------------------- text hygiene
def clean_text(value: Any, max_len: int) -> str:
    """Strip control chars, HTML, links; collapse whitespace; truncate. Non-strings => ''."""
    if not isinstance(value, str):
        return ""
    s = _CTRL_RE.sub("", value)
    s = _TAG_RE.sub("", s)
    s = _URL_RE.sub("", s)
    s = _WS_RE.sub(" ", s).strip()
    if len(s) > max_len:
        s = s[:max_len].rsplit(" ", 1)[0].rstrip(" ,;:-") + "…"
    return s


def _has_banned_claim(text: str) -> bool:
    return any(p.search(text) for p in _BANNED_CLAIMS)


def unsupported_numbers(text: str, allowed: set[str]) -> list[str]:
    bad = []
    for m in _NUM_RE.finditer(text):
        tok = m.group(0)
        if tok in allowed:
            continue
        try:
            f = float(tok)
        except ValueError:
            continue
        if f <= 10 and f == int(f):      # small counts ("3 drills", "2 sets")
            continue
        bad.append(tok)
    return bad


def _wrong_shot(text: str, payload: EvidencePayload) -> bool:
    """True if the text names a shot type that is not the (reliable) classified label."""
    label = payload.shot["label"] if payload.shot["reliable"] else None
    low = text.lower()
    for name in SHOT_TYPES:
        if name.lower() in low and name != label:
            return True
    return False


def _claim_problem(text: str, payload: EvidencePayload) -> Optional[str]:
    if _has_banned_claim(text):
        return "unsupported_claim"
    if unsupported_numbers(text, payload.allowed_numbers):
        return "unsupported_number"
    if _wrong_shot(text, payload):
        return "wrong_shot"
    return None


# --------------------------------------------------------------------------- evidence refs
def _ref(payload: EvidencePayload, key: str) -> dict:
    item = payload.available[key]
    return {"key": key, "label": item.label, "value": item.value, "unit": item.unit}


def _key_check(keys: Any, payload: EvidencePayload) -> tuple[Optional[list[str]], Optional[str]]:
    """Returns (clean_keys, None) or (None, reason)."""
    if not isinstance(keys, list):
        return None, "malformed_evidence"
    clean: list[str] = []
    for k in keys[:MAX_RAW_ITEMS]:
        if not isinstance(k, str):
            return None, "malformed_evidence"
        k = k.strip()
        if k in payload.available:
            if k not in clean:
                clean.append(k)
        elif k in payload.unavailable:
            return None, "unavailable_metric"
        else:
            return None, "unknown_metric"
    if not clean:
        return None, "no_evidence"
    return clean[:MAX_ITEMS["evidence"]], None


def _score_value(payload: EvidencePayload, key: str) -> Optional[float]:
    return payload.scores.get(key.split(".", 1)[1]) if key.startswith("score.") else None


def _supports_strength(keys: list[str], payload: EvidencePayload) -> bool:
    for k in keys:
        if k.startswith("score."):
            v = _score_value(payload, k)
            if v is not None and v >= SUPPORTIVE_MIN_SCORE:
                return True
        elif "raised" in payload.attention.get(k, set()):
            return True
    return False


def _supports_improvement(keys: list[str], payload: EvidencePayload) -> bool:
    for k in keys:
        if k.startswith("score."):
            v = _score_value(payload, k)
            if v is not None and v < IMPROVEMENT_MAX_SCORE:
                return True
        elif "lowered" in payload.attention.get(k, set()):
            return True
    return False


# --------------------------------------------------------------------------- sections
def _points(raw: list, kind: str, payload: EvidencePayload, report: ValidationReport) -> list[dict]:
    out: list[dict] = []
    for item in raw[:MAX_RAW_ITEMS]:
        if len(out) >= MAX_ITEMS[kind]:
            break
        if not isinstance(item, dict):
            report.drop(f"{kind}:malformed_item")
            continue
        title = clean_text(item.get("title"), MAX_LEN["title"])
        expl = clean_text(item.get("explanation"), MAX_LEN["explanation"])
        if not title or not expl:
            report.drop(f"{kind}:malformed_item")
            continue
        keys, reason = _key_check(item.get("evidence"), payload)
        if reason:
            report.drop(f"{kind}:{reason}")
            continue
        problem = _claim_problem(f"{title} {expl}", payload)
        if problem:
            report.drop(f"{kind}:{problem}")
            continue
        supported = _supports_strength(keys, payload) if kind == "strengths" else _supports_improvement(keys, payload)
        if not supported:
            report.drop(f"{kind}:no_directional_support")
            continue
        out.append({"title": title, "explanation": expl, "evidence": [_ref(payload, k) for k in keys]})
    return out


def _notes(raw: list, payload: EvidencePayload, report: ValidationReport) -> list[dict]:
    out: list[dict] = []
    for item in raw[:MAX_RAW_ITEMS]:
        if len(out) >= MAX_ITEMS["notes"]:
            break
        if not isinstance(item, dict) or not isinstance(item.get("metric"), str):
            report.drop("note:malformed_item")
            continue
        key = item["metric"].strip()
        if key not in payload.available:
            report.drop("note:unavailable_metric" if key in payload.unavailable else "note:unknown_metric")
            continue
        text = clean_text(item.get("plain_language"), MAX_LEN["note"])
        if not text:
            report.drop("note:malformed_item")
            continue
        problem = _claim_problem(text, payload)
        if problem:
            report.drop(f"note:{problem}")
            continue
        out.append({"metric": _ref(payload, key), "plain_language": text})
    return out


def _drills(raw: list, payload: EvidencePayload, report: ValidationReport) -> list[dict]:
    out: list[dict] = []
    names: set[str] = set()
    for item in raw[:MAX_RAW_ITEMS]:
        if len(out) >= MAX_ITEMS["drills"]:
            break
        if not isinstance(item, dict):
            report.drop("drill:malformed_item")
            continue
        name = clean_text(item.get("name"), MAX_LEN["drill_name"])
        purpose = clean_text(item.get("purpose"), MAX_LEN["purpose"])
        reps = clean_text(item.get("reps_or_duration"), MAX_LEN["reps"])
        steps_raw = item.get("steps")
        if not name or not purpose or not isinstance(steps_raw, list):
            report.drop("drill:malformed_item")
            continue
        steps = [s for s in (clean_text(x, MAX_LEN["step"]) for x in steps_raw[:MAX_ITEMS["steps"]]) if s]
        if len(steps) < 2:
            report.drop("drill:too_few_steps")
            continue
        key = item.get("target_metric")
        if not isinstance(key, str) or key.strip() not in payload.available:
            report.drop("drill:unavailable_metric" if isinstance(key, str) and key.strip() in payload.unavailable
                        else "drill:unknown_metric")
            continue
        key = key.strip()
        if not _supports_improvement([key], payload):
            report.drop("drill:no_evidence_of_need")
            continue
        if name.lower() in names:
            report.drop("drill:duplicate")
            continue
        names.add(name.lower())
        out.append({"name": name, "purpose": purpose, "target_metric": _ref(payload, key),
                    "steps": steps, "reps_or_duration": reps or "Repeat until the movement feels smooth"})
    return out


def _limitations(raw: list, payload: EvidencePayload) -> list[str]:
    server = " ".join(payload.limitations).lower()
    out: list[str] = []
    for x in raw[:MAX_RAW_ITEMS]:
        s = clean_text(x, MAX_LEN["limitation"])
        if s and s.lower() not in server and s.lower() not in [o.lower() for o in out]:
            out.append(s)
        if len(out) >= MAX_ITEMS["limitations"]:
            break
    return out


# --------------------------------------------------------------------------- deterministic text
def deterministic_shot_text(payload: EvidencePayload) -> str:
    if payload.shot["reliable"]:
        return (f"The shot classifier identified this as a {payload.shot['label']} "
                f"({round((payload.shot['confidence'] or 0) * 100)}% confidence).")
    if payload.shot["confidence"] is not None:
        return ("The shot type could not be identified with enough confidence, so no shot-specific "
                "advice is given.")
    return "Shot classification was not available for this analysis."


def fallback_summary(payload: EvidencePayload) -> str:
    """Built only from authoritative numbers; used when the LLM summary is missing or unsupported."""
    parts: list[str] = []
    overall = payload.scores.get("overall")
    if overall is not None:
        parts.append(f"Your overall score for this video is {round(overall)} out of 100.")
    comps = {n: v for n, v in payload.scores.items() if n != "overall" and v is not None}
    if comps:
        best = max(comps, key=comps.get)
        worst = min(comps, key=comps.get)
        if len(comps) > 1 and best != worst:
            parts.append(f"Your strongest measured area was {label_for('score.' + best).replace(' score', '').lower()} "
                         f"({round(comps[best])}); the area with the most room to improve was "
                         f"{label_for('score.' + worst).replace(' score', '').lower()} ({round(comps[worst])}).")
        else:
            only = label_for("score." + best).replace(" score", "").lower()
            parts.append(f"The measured area for this video was {only} ({round(comps[best])}).")
    parts.append("Use the details below as a guide for your next practice session.")
    return " ".join(parts)


def assemble_feedback(payload: EvidencePayload, *, shot_text: str, strengths: list, improvements: list,
                      notes: list, drills: list, extra_limitations: list, summary: str) -> dict:
    return {
        "shot": {"label": payload.shot["label"], "confidence": payload.shot["confidence"],
                 "reliable": bool(payload.shot["reliable"]), "explanation": shot_text},
        "strengths": strengths, "improvements": improvements, "measurement_notes": notes, "drills": drills,
        "limitations": list(payload.limitations) + list(extra_limitations),
        "coaching_summary": summary, "disclaimer": DISCLAIMER,
    }


def insufficient_evidence_feedback(payload: EvidencePayload) -> dict:
    """No LLM call: not enough measured evidence to coach on. Returned as an honest limitation."""
    return assemble_feedback(
        payload, shot_text=deterministic_shot_text(payload), strengths=[], improvements=[], notes=[], drills=[],
        extra_limitations=["There was not enough reliable measured evidence in this analysis to give "
                           "coaching feedback. Try again with a clear, well-lit, full-body video."],
        summary="AthliX could not compute enough reliable scores for this video to give evidence-based "
                "coaching feedback.",
    )


# --------------------------------------------------------------------------- entry point
def validate_and_sanitize(llm_text: Any, payload: EvidencePayload) -> tuple[dict, ValidationReport]:
    obj = llm_text if isinstance(llm_text, dict) else parse_llm_json(llm_text)

    for key, typ in _REQUIRED.items():
        if key not in obj or not isinstance(obj[key], typ):
            raise LLMError("LLM_BAD_RESPONSE", f"field '{key}' missing or wrong type")

    report = ValidationReport()

    # shot explanation: never allowed to assert a shot the classifier did not (reliably) report
    shot_text = clean_text(obj["shot_explanation"], MAX_LEN["shot"])
    if not payload.shot["reliable"] or not shot_text or _claim_problem(shot_text, payload):
        if shot_text and payload.shot["reliable"]:
            report.drop("shot_explanation:replaced")
        shot_text = deterministic_shot_text(payload)
    elif payload.shot["label"] and payload.shot["label"].lower() not in shot_text.lower():
        shot_text = f"{deterministic_shot_text(payload)} {shot_text}"

    strengths = _points(obj["strengths"], "strengths", payload, report)
    improvements = _points(obj["improvements"], "improvements", payload, report)
    notes = _notes(obj["measurement_notes"], payload, report)
    drills = _drills(obj["drills"], payload, report)

    if not (strengths or improvements or drills):
        raise LLMError("LLM_EMPTY_RESPONSE", f"nothing evidence-backed survived validation: {report.dropped}")

    summary = clean_text(obj["coaching_summary"], MAX_LEN["summary"])
    if not summary or _claim_problem(summary, payload):
        report.drop("summary:replaced")
        summary = fallback_summary(payload)

    extra = _limitations(obj["limitations"], payload)
    if report.dropped:
        extra.append("Some AI-written points were removed because they were not supported by the "
                     "measurements AthliX actually has.")

    return assemble_feedback(payload, shot_text=shot_text, strengths=strengths, improvements=improvements,
                             notes=notes, drills=drills, extra_limitations=extra, summary=summary), report
