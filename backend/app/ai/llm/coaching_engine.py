"""
CoachingEngine: the decision logic for AI coaching feedback, independent of FastAPI and SQLAlchemy.

  store  : persistence adapter (see app/services/llm_feedback_store.py); plain sync methods:
             get(analysis_id)                      -> FeedbackRecord | None
             load_snapshot(analysis_id)            -> dict (see evidence.py)
             try_claim(analysis_id, now, stale_before) -> FeedbackRecord | None   (atomic; None = lost the race)
             save_result(analysis_id, **fields)    -> FeedbackRecord
  client : GrokClient-like object with `async generate_json(...)`

Guarantees:
  * a completed analysis is only ever sent to the LLM ONCE successfully (READY rows are cached forever);
  * concurrent requests (double clicks, React StrictMode) can't start two LLM calls (atomic claim);
  * failed attempts are rate-limited (cooldown) and capped (max attempts) to protect API spend;
  * every failure is converted into a stored FAILED state with a safe message - the lock never sticks;
  * the engine never reads or writes numeric scores; it only stores the validated feedback text.
"""
import asyncio
import hashlib
import json
import traceback
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Optional

from app.ai.llm._log import logger
from app.ai.llm.errors import LLMError, redact_secrets
from app.ai.llm.evidence import build_evidence_payload
from app.ai.llm.prompt import PROMPT_VERSION, SYSTEM_PROMPT, build_output_schema, build_user_message
from app.ai.llm.validator import insufficient_evidence_feedback, validate_and_sanitize

READY, GENERATING, FAILED = "READY", "GENERATING", "FAILED"
NOT_GENERATED, UNAVAILABLE = "NOT_GENERATED", "UNAVAILABLE"


def utcnow() -> datetime:
    """Naive UTC (matches how the DB stores timestamps)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


@dataclass
class FeedbackRecord:
    analysis_id: int
    status: str
    source: Optional[str] = None            # "llm" | "insufficient_evidence"
    feedback: Optional[dict] = None
    llm_model: Optional[str] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    attempts: int = 0
    updated_at: Optional[datetime] = None
    generated_at: Optional[datetime] = None


@dataclass(frozen=True)
class CoachingPolicy:
    configured: bool
    model: str = ""
    retry_cooldown_seconds: float = 10.0
    max_attempts: int = 5
    stale_after_seconds: float = 210.0      # a GENERATING row older than this is considered abandoned


def _iso(dt: Optional[datetime]) -> Optional[str]:
    return dt.isoformat() + "Z" if dt else None


class CoachingEngine:
    def __init__(self, store: Any, client_factory: Callable[[], Any], policy: CoachingPolicy,
                 now: Callable[[], datetime] = utcnow, io: Optional[Callable[..., Any]] = None):
        self.store = store
        self._client_factory = client_factory
        self.policy = policy
        self._now = now
        self._io = io or asyncio.to_thread       # sync DB work never blocks the event loop

    # ------------------------------------------------------------------ response shaping
    def _resp(self, analysis_id: int, status: str, *, record: Optional[FeedbackRecord] = None,
              feedback: Optional[dict] = None, error_code: Optional[str] = None) -> dict:
        error = None
        if error_code:
            error = {"code": error_code, "message": LLMError(error_code).user_message}
        return {
            "analysis_id": analysis_id, "status": status, "configured": self.policy.configured,
            "feedback": feedback, "error": error,
            "generated_at": _iso(record.generated_at) if record else None,
            "model": record.llm_model if record else None,
            "source": record.source if record else None,
        }

    def _from_record(self, rec: FeedbackRecord) -> dict:
        if rec.status == READY:
            if isinstance(rec.feedback, dict):
                return self._resp(rec.analysis_id, READY, record=rec, feedback=rec.feedback)
            return self._resp(rec.analysis_id, FAILED, record=rec, error_code="LLM_STORED_FEEDBACK_INVALID")
        if rec.status == GENERATING:
            return self._resp(rec.analysis_id, GENERATING, record=rec)
        return self._resp(rec.analysis_id, FAILED, record=rec, error_code=rec.error_code or "LLM_INTERNAL_ERROR")

    def _is_stale(self, rec: FeedbackRecord) -> bool:
        if rec.updated_at is None:
            return True
        return (self._now() - rec.updated_at).total_seconds() > self.policy.stale_after_seconds

    # ------------------------------------------------------------------ read-only state (no LLM call)
    def get_state(self, analysis_id: int) -> dict:
        rec = self.store.get(analysis_id)
        if rec is not None and rec.status == READY:
            return self._from_record(rec)
        if not self.policy.configured:
            return self._resp(analysis_id, UNAVAILABLE, error_code="LLM_NOT_CONFIGURED")
        if rec is None:
            return self._resp(analysis_id, NOT_GENERATED)
        if rec.status == GENERATING and self._is_stale(rec):
            return self._resp(analysis_id, NOT_GENERATED)
        return self._from_record(rec)

    # ------------------------------------------------------------------ generation
    async def generate(self, analysis_id: int) -> dict:
        rec = await self._io(self.store.get, analysis_id)
        if rec is not None and rec.status == READY:
            return self._from_record(rec)                       # cached: never call the LLM twice
        if not self.policy.configured:
            return self._resp(analysis_id, UNAVAILABLE, error_code="LLM_NOT_CONFIGURED")

        if rec is not None and rec.status == GENERATING and not self._is_stale(rec):
            return self._from_record(rec)                       # someone else is already generating
        if rec is not None and rec.status == FAILED:
            if rec.attempts >= self.policy.max_attempts:
                return self._resp(analysis_id, FAILED, record=rec, error_code="LLM_ATTEMPTS_EXHAUSTED")
            if rec.updated_at and (self._now() - rec.updated_at).total_seconds() < self.policy.retry_cooldown_seconds:
                return self._from_record(rec)                   # too soon to retry

        snapshot = await self._io(self.store.load_snapshot, analysis_id)
        payload = build_evidence_payload(snapshot)

        if not payload.sufficient:
            # Not enough measured evidence: say so honestly instead of asking an LLM to guess.
            saved = await self._io(
                self.store.save_result, analysis_id, status=READY, source="insufficient_evidence",
                feedback=insufficient_evidence_feedback(payload), llm_model=None, error_code=None,
                error_message=None, input_hash=None, prompt_version=PROMPT_VERSION)
            return self._from_record(saved)

        now = self._now()
        stale_before = now - timedelta(seconds=self.policy.stale_after_seconds)
        claimed = await self._io(self.store.try_claim, analysis_id, now, stale_before)
        if claimed is None:                                     # lost the race to another request
            other = await self._io(self.store.get, analysis_id)
            return self._from_record(other) if other else self._resp(analysis_id, GENERATING)

        input_hash = hashlib.sha256(json.dumps(payload.public, sort_keys=True).encode()).hexdigest()
        try:
            client = self._client_factory()
            raw_text, meta = await client.generate_json(
                SYSTEM_PROMPT, build_user_message(payload), build_output_schema(sorted(payload.available)),
                analysis_id=analysis_id)
            feedback, report = validate_and_sanitize(raw_text, payload)
            if report.dropped:
                logger.info(f"Coaching feedback sanitised analysis_id={analysis_id} dropped={report.dropped}")
            saved = await self._io(
                self.store.save_result, analysis_id, status=READY, source="llm", feedback=feedback,
                llm_model=meta.get("model"), error_code=None, error_message=None, input_hash=input_hash,
                prompt_version=PROMPT_VERSION)
            return self._from_record(saved)
        except LLMError as e:
            code = e.code
        except Exception:  # noqa: BLE001 - never leave the row stuck in GENERATING
            logger.error(f"Unexpected error generating coaching feedback analysis_id={analysis_id}\n"
                         f"{redact_secrets(traceback.format_exc())}")
            code = "LLM_INTERNAL_ERROR"
        failed_msg = LLMError(code).user_message
        saved = await self._io(
            self.store.save_result, analysis_id, status=FAILED, source=None, feedback=None, llm_model=None,
            error_code=code, error_message=failed_msg, input_hash=input_hash, prompt_version=PROMPT_VERSION)
        return self._from_record(saved)
