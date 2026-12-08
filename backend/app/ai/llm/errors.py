"""LLM error type. `detail` is for server logs only; `user_message` is the only text shown to users."""
import re

_KEY_LIKE = re.compile(r"(xai-[A-Za-z0-9_\-]{8,}|bearer\s+[A-Za-z0-9_\-\.]{8,})", re.I)


def redact_secrets(text) -> str:
    """Defence in depth: mask anything that looks like an xAI key / bearer token before logging."""
    return _KEY_LIKE.sub("***", str(text or ""))

USER_MESSAGES = {
    "LLM_NOT_CONFIGURED": "AI coaching feedback is not enabled on this server.",
    "LLM_AUTH_FAILED": "AI coaching is temporarily unavailable because of a server configuration problem.",
    "LLM_MODEL_NOT_FOUND": "AI coaching is temporarily unavailable because of a server configuration problem.",
    "LLM_BAD_REQUEST": "AI coaching is temporarily unavailable. Please try again later.",
    "LLM_RATE_LIMITED": "The AI coaching service is busy right now. Please try again in a minute.",
    "LLM_TIMEOUT": "The AI coach took too long to respond. Please try again.",
    "LLM_UNAVAILABLE": "The AI coaching service could not be reached. Please try again shortly.",
    "LLM_BAD_RESPONSE": "The AI coach returned an unusable answer. Please try again.",
    "LLM_EMPTY_RESPONSE": "The AI coach could not produce feedback that is backed by your measurements. Please try again.",
    "LLM_REFUSED": "The AI coach could not produce feedback for this analysis.",
    "LLM_ATTEMPTS_EXHAUSTED": "AI feedback could not be generated for this analysis after several attempts.",
    "LLM_STORED_FEEDBACK_INVALID": "Saved AI feedback could not be read. Please generate it again.",
    "LLM_INTERNAL_ERROR": "Something went wrong while generating AI feedback. Please try again.",
}


class LLMError(Exception):
    def __init__(self, code: str, detail: str = "", *, retryable: bool = False,
                 retry_after: float | None = None):
        self.code = code
        self.detail = detail
        self.retryable = retryable
        self.retry_after = retry_after      # seconds, from a provider Retry-After header (if any)
        super().__init__(f"{code}: {detail}" if detail else code)

    @property
    def user_message(self) -> str:
        return USER_MESSAGES.get(self.code, USER_MESSAGES["LLM_INTERNAL_ERROR"])
