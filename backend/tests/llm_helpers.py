"""Helpers for the Grok coaching tests. Nothing here talks to the network or uses a real API key."""
import copy
import json
from datetime import datetime
from typing import Optional

from app.ai.llm.coaching_engine import FeedbackRecord, READY, GENERATING, FAILED
from app.ai.llm.grok_client import HttpResult

FAKE_KEY = "xai-TESTKEY-1234567890abcdef"


def make_snapshot(**overrides) -> dict:
    snap = {
        "analysis_id": 7, "predicted_shot": "Cover Drive", "shot_confidence": 0.84,
        "scores": {"overall": 71.5, "footwork": 58.2, "bat_swing": 78.0, "balance": 88.4,
                   "timing": 70.0, "head_stability": 82.0},
        "reliability": "HIGH", "pose_quality": 0.93, "is_demo": False,
        "features": {"stride_length_mean": 0.312, "head_displacement_mean": 0.081,
                     "knee_symmetry_diff_mean": 9.4, "backswing_duration": 0.4},
        "shap": [
            {"model": "footwork", "feature": "stride_length_mean", "value": 0.312, "shap_value": -0.12,
             "impact": "negative"},
            {"model": "balance", "feature": "head_displacement_mean", "value": 0.081, "shap_value": 0.18,
             "impact": "positive"},
        ],
        "rule_strengths": ["Good balance"], "rule_weaknesses": ["Footwork consistency"],
        "player_context": {"batting_style": "right-hand", "primary_role": "Batsman"},
        "low_confidence_threshold": 0.55,
    }
    snap.update(overrides)
    return snap


def good_llm_output() -> dict:
    """A well-formed, fully evidence-backed answer for make_snapshot()."""
    return {
        "shot_explanation": "A cover drive is a front-foot shot played through the off side.",
        "strengths": [{
            "title": "Steady head position",
            "explanation": "Your head stayed close to your shoulder line, and your balance score is 88.",
            "evidence": ["score.balance", "head_displacement_mean"]}],
        "improvements": [{
            "title": "Repeatable stride",
            "explanation": "The footwork model's prediction was influenced downward by your stride-length "
                           "measurement, and your footwork score is 58.",
            "evidence": ["score.footwork", "stride_length_mean"]}],
        "measurement_notes": [{
            "metric": "stride_length_mean",
            "plain_language": "A rough proxy for how far apart your feet were front to back."}],
        "drills": [{
            "name": "Cone stride drill", "purpose": "Build a repeatable front-foot stride.",
            "target_metric": "stride_length_mean",
            "steps": ["Place a cone at a comfortable stride distance", "Step to the cone with your front foot",
                      "Hold your balance for 2 seconds"],
            "reps_or_duration": "3 sets of 8"}],
        "limitations": ["Only one clip was analysed."],
        "coaching_summary": "Your balance is a real strength. Focus next on a repeatable front-foot stride.",
    }


def ok_response(output: dict | str, *, with_reasoning: bool = True) -> HttpResult:
    """A Responses-API style 200 reply (reasoning item first, then the message)."""
    text = output if isinstance(output, str) else json.dumps(output)
    items = []
    if with_reasoning:
        items.append({"type": "reasoning", "id": "rs_1", "summary": []})
    items.append({"type": "message", "role": "assistant",
                  "content": [{"type": "output_text", "text": text}]})
    return HttpResult(200, {"status": "completed", "model": "grok-test", "output": items,
                            "usage": {"input_tokens": 100, "output_tokens": 200}})


def error_response(status: int, headers: Optional[dict] = None) -> HttpResult:
    return HttpResult(status, {"error": {"message": f"boom {status}"}}, f'{{"error":"boom {status}"}}',
                      headers or {})


class ScriptedPost:
    """Fake transport: returns/raises scripted results in order and records every request body."""

    def __init__(self, *script):
        self.script = list(script)
        self.calls: list[dict] = []

    async def __call__(self, url, headers, body, timeout):
        self.calls.append({"url": url, "headers": headers, "body": copy.deepcopy(body), "timeout": timeout})
        step = self.script.pop(0) if len(self.script) > 1 else self.script[0]
        if isinstance(step, Exception):
            raise step
        return step


async def no_sleep(_seconds: float) -> None:
    return None


class FakeClient:
    """Stands in for GrokClient inside the engine tests."""

    def __init__(self, text: str | dict | Exception, delay: float = 0.0):
        self.text, self.calls, self.delay, self.last_user_message = text, 0, delay, None

    async def generate_json(self, system_prompt, user_message, schema, *, analysis_id=None):
        import asyncio
        self.calls += 1
        self.last_user_message = user_message
        if self.delay:
            await asyncio.sleep(self.delay)
        if isinstance(self.text, Exception):
            raise self.text
        out = self.text if isinstance(self.text, str) else json.dumps(self.text)
        return out, {"model": "grok-test"}


class FakeStore:
    """In-memory FeedbackStore with the same claim semantics as the SQLAlchemy store."""

    def __init__(self, snapshot: dict, clock=None):
        self.snapshot, self.rec = snapshot, None
        self.clock = clock or (lambda: datetime(2026, 10, 1, 12, 0, 0))
        self.saved: list[dict] = []

    def get(self, analysis_id):
        return None if self.rec is None else copy.copy(self.rec)

    def load_snapshot(self, analysis_id):
        return copy.deepcopy(self.snapshot)

    def try_claim(self, analysis_id, now, stale_before):
        r = self.rec
        if r is None:
            self.rec = FeedbackRecord(analysis_id, GENERATING, attempts=1, updated_at=now)
            return copy.copy(self.rec)
        if r.status == FAILED or (r.status == GENERATING and r.updated_at and r.updated_at < stale_before):
            r.status, r.attempts, r.error_code, r.error_message, r.updated_at = GENERATING, r.attempts + 1, None, None, now
            return copy.copy(r)
        return None

    def save_result(self, analysis_id, *, status, source, feedback, llm_model, error_code, error_message,
                    input_hash, prompt_version):
        r = self.rec or FeedbackRecord(analysis_id, status)
        r.status, r.source, r.feedback, r.llm_model = status, source, feedback, llm_model
        r.error_code, r.error_message, r.updated_at = error_code, error_message, self.clock()
        r.generated_at = self.clock() if status == READY else None
        self.rec = r
        self.saved.append({"status": status, "source": source})
        return copy.copy(r)
