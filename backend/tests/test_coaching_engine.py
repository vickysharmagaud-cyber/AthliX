"""CoachingEngine tests using an in-memory store and a mocked Grok client (no paid API usage)."""
import asyncio
import copy
from datetime import datetime, timedelta

from app.ai.llm.coaching_engine import (
    FAILED, GENERATING, NOT_GENERATED, READY, UNAVAILABLE, CoachingEngine, CoachingPolicy, FeedbackRecord,
)
from app.ai.llm.errors import LLMError
from llm_helpers import FakeClient, FakeStore, good_llm_output, make_snapshot

T0 = datetime(2026, 10, 1, 12, 0, 0)


class Clock:
    def __init__(self):
        self.t = T0

    def __call__(self):
        return self.t

    def advance(self, seconds):
        self.t = self.t + timedelta(seconds=seconds)


def make_engine(client, snapshot=None, configured=True, **policy):
    clock = Clock()
    store = FakeStore(snapshot or make_snapshot(), clock=clock)
    pol = CoachingPolicy(configured=configured, model="grok-test", **policy)
    return CoachingEngine(store, lambda: client, pol, now=clock), store, clock


def gen(engine, aid=7):
    return asyncio.run(engine.generate(aid))


# ------------------------------------------------------------------ happy path & caching
def test_valid_feedback_is_generated_and_stored():
    client = FakeClient(good_llm_output())
    engine, store, _ = make_engine(client)
    res = gen(engine)
    assert res["status"] == READY and res["source"] == "llm" and res["model"] == "grok-test"
    assert res["feedback"]["strengths"][0]["evidence"][0]["key"] == "score.balance"
    assert store.rec.status == READY and store.rec.attempts == 1 and client.calls == 1


def test_prompt_sent_to_llm_contains_only_evidence_and_no_secrets():
    client = FakeClient(good_llm_output())
    engine, _, _ = make_engine(client)
    gen(engine)
    assert "<analysis_data>" in client.last_user_message and "score.footwork" in client.last_user_message
    assert "xai-" not in client.last_user_message


def test_completed_analysis_is_never_sent_twice():
    client = FakeClient(good_llm_output())
    engine, _, _ = make_engine(client)
    first, second = gen(engine), gen(engine)
    assert client.calls == 1 and second["status"] == READY and second["feedback"] == first["feedback"]


def test_get_state_before_and_after_generation():
    engine, _, _ = make_engine(FakeClient(good_llm_output()))
    assert engine.get_state(7)["status"] == NOT_GENERATED
    gen(engine)
    assert engine.get_state(7)["status"] == READY


# ------------------------------------------------------------------ configuration
def test_missing_api_key_reports_unavailable_without_calling_llm():
    client = FakeClient(good_llm_output())
    engine, store, _ = make_engine(client, configured=False)
    res = gen(engine)
    assert res["status"] == UNAVAILABLE and res["error"]["code"] == "LLM_NOT_CONFIGURED"
    assert res["configured"] is False and client.calls == 0 and store.rec is None
    assert engine.get_state(7)["status"] == UNAVAILABLE


def test_cached_feedback_stays_visible_if_llm_is_later_disabled():
    client = FakeClient(good_llm_output())
    engine, store, clock = make_engine(client)
    gen(engine)
    off = CoachingEngine(store, lambda: client, CoachingPolicy(configured=False), now=clock)
    assert off.get_state(7)["status"] == READY and gen(off)["status"] == READY and client.calls == 1


# ------------------------------------------------------------------ provider failures
def test_provider_timeout_is_stored_as_failed_with_safe_message():
    engine, store, _ = make_engine(FakeClient(LLMError("LLM_TIMEOUT", "internal detail xyz", retryable=True)))
    res = gen(engine)
    assert res["status"] == FAILED and res["error"]["code"] == "LLM_TIMEOUT"
    assert "xyz" not in res["error"]["message"] and store.rec.status == FAILED


def test_provider_errors_map_to_codes():
    for code in ("LLM_AUTH_FAILED", "LLM_RATE_LIMITED", "LLM_UNAVAILABLE", "LLM_REFUSED"):
        engine, _, _ = make_engine(FakeClient(LLMError(code, "d")))
        assert gen(engine)["error"]["code"] == code


def test_unexpected_exception_never_leaves_row_generating():
    engine, store, _ = make_engine(FakeClient(RuntimeError("secret internals: xai-KEY")))
    res = gen(engine)
    assert res["status"] == FAILED and res["error"]["code"] == "LLM_INTERNAL_ERROR"
    assert "secret" not in str(res) and store.rec.status == FAILED


def test_failed_attempt_can_be_retried_after_cooldown_only():
    client = FakeClient(LLMError("LLM_TIMEOUT", "t", retryable=True))
    engine, store, clock = make_engine(client, retry_cooldown_seconds=10)
    assert gen(engine)["status"] == FAILED and client.calls == 1
    clock.advance(3)
    assert gen(engine)["status"] == FAILED and client.calls == 1          # still cooling down: no new call
    clock.advance(20)
    client.text = good_llm_output()
    res = gen(engine)
    assert res["status"] == READY and client.calls == 2 and store.rec.attempts == 2


def test_attempts_are_capped_to_protect_api_spend():
    client = FakeClient(LLMError("LLM_TIMEOUT", "t", retryable=True))
    engine, store, clock = make_engine(client, retry_cooldown_seconds=0, max_attempts=3)
    for _ in range(3):
        clock.advance(1)
        gen(engine)
    clock.advance(1)
    res = gen(engine)
    assert client.calls == 3 and res["error"]["code"] == "LLM_ATTEMPTS_EXHAUSTED"


# ------------------------------------------------------------------ bad model output
def test_malformed_json_is_failed_not_shown():
    engine, _, _ = make_engine(FakeClient("this is not json"))
    res = gen(engine)
    assert res["status"] == FAILED and res["error"]["code"] == "LLM_BAD_RESPONSE" and res["feedback"] is None


def test_only_nonexistent_metrics_is_rejected():
    out = good_llm_output()
    out.update(strengths=[{"title": "x", "explanation": "nice", "evidence": ["made_up"]}], improvements=[], drills=[])
    res = gen(make_engine(FakeClient(out))[0])
    assert res["status"] == FAILED and res["error"]["code"] == "LLM_EMPTY_RESPONSE"


def test_partially_unsupported_answer_is_sanitised_and_flagged():
    out = good_llm_output()
    out["strengths"].append({"title": "Fast wrists", "explanation": "Great.", "evidence": ["ghost_metric"]})
    res = gen(make_engine(FakeClient(out))[0])
    assert res["status"] == READY and len(res["feedback"]["strengths"]) == 1
    assert any("removed" in lim for lim in res["feedback"]["limitations"])


# ------------------------------------------------------------------ evidence handling
def test_low_confidence_shot_is_communicated_as_uncertain():
    snap = make_snapshot(predicted_shot=None, shot_confidence=0.31)
    out = good_llm_output()
    out["shot_explanation"] = "A cover drive!"
    res = gen(make_engine(FakeClient(out), snap)[0])
    shot = res["feedback"]["shot"]
    assert shot["reliable"] is False and shot["label"] is None and "Cover Drive" not in shot["explanation"]


def test_insufficient_evidence_returns_limitation_without_calling_llm():
    scores = {k: None for k in ["overall", "footwork", "bat_swing", "balance", "timing", "head_stability"]}
    client = FakeClient(good_llm_output())
    engine, store, _ = make_engine(client, make_snapshot(scores=scores))
    res = gen(engine)
    assert res["status"] == READY and res["source"] == "insufficient_evidence" and client.calls == 0
    assert res["feedback"]["strengths"] == [] and res["feedback"]["drills"] == []
    assert any("not enough reliable measured evidence" in lim for lim in res["feedback"]["limitations"])


def test_incomplete_observations_still_work_with_scores_only():
    snap = make_snapshot(features={}, shap=[], rule_strengths=[], rule_weaknesses=[], player_context={},
                         scores={"overall": 60.0, "footwork": 55.0, "bat_swing": None, "balance": None,
                                 "timing": None, "head_stability": None})
    out = {"shot_explanation": "", "strengths": [], "measurement_notes": [], "drills": [],
           "improvements": [{"title": "Footwork", "explanation": "Your footwork score is 55, the lowest measured area.",
                             "evidence": ["score.footwork"]}],
           "limitations": [], "coaching_summary": "Focus on your footwork."}
    res = gen(make_engine(FakeClient(out), snap)[0])
    assert res["status"] == READY and res["feedback"]["improvements"][0]["evidence"][0]["value"] == 55.0
    assert any("were not available" in lim for lim in res["feedback"]["limitations"])


def test_feedback_never_carries_its_own_scores():
    res = gen(make_engine(FakeClient(good_llm_output()))[0])
    assert "scores" not in res["feedback"] and "overall" not in res["feedback"]


def test_scores_in_snapshot_are_not_modified():
    snap = make_snapshot()
    before = copy.deepcopy(snap["scores"])
    engine, store, _ = make_engine(FakeClient(good_llm_output()), snap)
    gen(engine)
    assert store.snapshot["scores"] == before


# ------------------------------------------------------------------ concurrency / stale locks
def test_concurrent_requests_make_a_single_llm_call():
    async def both():
        return await asyncio.gather(engine.generate(7), engine.generate(7))

    client = FakeClient(good_llm_output(), delay=0.05)
    engine, _, _ = make_engine(client)
    a, b = asyncio.run(both())
    assert client.calls == 1
    assert sorted([a["status"], b["status"]]) == [GENERATING, READY]


def test_fresh_generating_row_is_not_restarted():
    client = FakeClient(good_llm_output())
    engine, store, clock = make_engine(client)
    store.rec = FeedbackRecord(7, GENERATING, attempts=1, updated_at=clock())
    assert gen(engine)["status"] == GENERATING and client.calls == 0
    assert engine.get_state(7)["status"] == GENERATING


def test_stale_generating_row_is_reclaimed():
    client = FakeClient(good_llm_output())
    engine, store, clock = make_engine(client, stale_after_seconds=60)
    store.rec = FeedbackRecord(7, GENERATING, attempts=1, updated_at=clock())
    clock.advance(120)
    assert engine.get_state(7)["status"] == NOT_GENERATED
    assert gen(engine)["status"] == READY and client.calls == 1
