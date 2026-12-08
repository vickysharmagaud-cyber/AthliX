"""
Minimal async client for the xAI Responses API (POST {base}/responses).

Verified against the xAI docs (Chat Completions is "legacy"; new features land on Responses):
  - request : {"model", "input": [{"role","content"}...], "max_output_tokens", "store": false,
               "text": {"format": {"type": "json_schema", "name", "schema", "strict": true}}}
  - response: {"status", "output": [ {"type": "reasoning"...}, {"type": "message",
               "content": [{"type": "output_text", "text": "..."}]} ], "usage": {...}}
  - `store: false` => xAI does not keep the conversation server-side (player data stays with us).

The HTTP layer is injected (`post`) so tests never touch the network and the key never leaves this
module: it is only placed in the Authorization header, and every log/error string is redacted.
"""
import asyncio
import time
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Optional

from app.ai.llm._log import logger
from app.ai.llm.errors import LLMError

SCHEMA_NAME = "athlix_coaching_feedback"
MAX_BACKOFF_SECONDS = 10.0


# --------------------------------------------------------------------------- transport layer
@dataclass
class HttpResult:
    status: int
    body: Any = None            # parsed JSON (dict) when the response was JSON, else None
    text: str = ""              # raw text (used only for redacted, truncated diagnostics)
    headers: dict = field(default_factory=dict)


class TransportError(Exception):
    """Network-level failure (DNS, connection reset, TLS...)."""


class TransportTimeout(TransportError):
    """Request exceeded the configured timeout."""


PostFn = Callable[[str, dict, dict, float], Awaitable[HttpResult]]


async def httpx_post(url: str, headers: dict, json_body: dict, timeout: float) -> HttpResult:
    """Production transport (httpx is already a backend dependency)."""
    import httpx  # imported lazily so the rest of the package has no hard dependency on it

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(timeout)) as client:
            r = await client.post(url, headers=headers, json=json_body)
    except httpx.TimeoutException as e:
        raise TransportTimeout(type(e).__name__) from None
    except httpx.HTTPError as e:
        raise TransportError(type(e).__name__) from None
    try:
        body = r.json()
    except ValueError:
        body = None
    return HttpResult(status=r.status_code, body=body, text=r.text[:2000], headers=dict(r.headers))


# --------------------------------------------------------------------------- config
@dataclass(frozen=True)
class GrokConfig:
    api_key: str = field(repr=False)            # never printed, even in repr()
    model: str
    base_url: str = "https://api.x.ai/v1"
    timeout_seconds: float = 90.0
    max_retries: int = 1
    temperature: Optional[float] = None
    max_output_tokens: int = 6000
    response_format: str = "json_schema"        # json_schema | json_object | none


from app.ai.llm.errors import _KEY_LIKE  # noqa: E402  (shared secret-masking pattern)


class GrokClient:
    def __init__(self, config: GrokConfig, post: Optional[PostFn] = None,
                 sleep: Optional[Callable[[float], Awaitable[None]]] = None):
        self._cfg = config
        self._post = post or httpx_post
        self._sleep = sleep or asyncio.sleep

    # ---- helpers
    def _redact(self, text: Any, limit: int = 240) -> str:
        s = str(text or "")
        key = self._cfg.api_key.strip()
        if key:
            s = s.replace(key, "***")
        s = _KEY_LIKE.sub("***", s)
        return s[:limit]

    def _url(self) -> str:
        base = self._cfg.base_url.strip().rstrip("/")
        local = base.startswith(("http://localhost", "http://127.0.0.1"))
        if not (base.startswith("https://") or local):
            # never send the key over plaintext HTTP to a remote host
            raise LLMError("LLM_NOT_CONFIGURED", "XAI_BASE_URL must use https")
        return f"{base}/responses"

    def _body(self, system_prompt: str, user_message: str, schema: dict, mode: str) -> dict:
        body: dict = {
            "model": self._cfg.model,
            "input": [{"role": "system", "content": system_prompt},
                      {"role": "user", "content": user_message}],
            "max_output_tokens": self._cfg.max_output_tokens,
            "store": False,
        }
        if self._cfg.temperature is not None:
            body["temperature"] = self._cfg.temperature
        if mode == "json_schema":
            body["text"] = {"format": {"type": "json_schema", "name": SCHEMA_NAME, "schema": schema,
                                       "strict": True}}
        elif mode == "json_object":
            body["text"] = {"format": {"type": "json_object"}}
        return body

    # ---- response interpretation
    def _interpret(self, res: HttpResult) -> tuple[str, dict]:
        st = res.status
        detail = f"http {st}: {self._redact(res.text)}"
        if st == 200:
            data = res.body
            if not isinstance(data, dict):
                raise LLMError("LLM_BAD_RESPONSE", "200 response was not a JSON object")
            if data.get("error"):
                raise LLMError("LLM_UNAVAILABLE", f"provider reported an error: {self._redact(data.get('error'))}",
                               retryable=True)
            if data.get("status") == "incomplete":
                reason = (data.get("incomplete_details") or {}).get("reason") if isinstance(
                    data.get("incomplete_details"), dict) else None
                raise LLMError("LLM_BAD_RESPONSE", f"response incomplete ({reason or 'unknown reason'})")
            texts, refused = [], False
            for item in data.get("output") or []:
                if not isinstance(item, dict) or item.get("type") != "message":
                    continue
                for c in item.get("content") or []:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "output_text" and isinstance(c.get("text"), str):
                        texts.append(c["text"])
                    elif c.get("type") == "refusal":
                        refused = True
            if not texts and isinstance(data.get("output_text"), str):
                texts.append(data["output_text"])
            if refused and not texts:
                raise LLMError("LLM_REFUSED", "model refused the request")
            if not texts:
                raise LLMError("LLM_BAD_RESPONSE", "no message text in response")
            usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
            meta = {"model": data.get("model") or self._cfg.model,
                    "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens")}
            return "".join(texts), meta

        retry_after = None
        try:
            retry_after = float((res.headers or {}).get("retry-after") or (res.headers or {}).get("Retry-After"))
        except (TypeError, ValueError):
            pass
        if st in (400, 422):
            raise LLMError("LLM_BAD_REQUEST", detail)
        if st in (401, 403, 402):
            raise LLMError("LLM_AUTH_FAILED", detail)
        if st == 404:
            raise LLMError("LLM_MODEL_NOT_FOUND", detail)
        if st == 408:
            raise LLMError("LLM_TIMEOUT", detail, retryable=True, retry_after=retry_after)
        if st == 429:
            raise LLMError("LLM_RATE_LIMITED", detail, retryable=True, retry_after=retry_after)
        if st >= 500:
            raise LLMError("LLM_UNAVAILABLE", detail, retryable=True, retry_after=retry_after)
        raise LLMError("LLM_UNAVAILABLE", detail)

    async def _once(self, url: str, headers: dict, body: dict) -> tuple[str, dict]:
        try:
            res = await self._post(url, headers, body, self._cfg.timeout_seconds)
        except TransportTimeout:
            raise LLMError("LLM_TIMEOUT", "request timed out", retryable=True) from None
        except TransportError as e:
            raise LLMError("LLM_UNAVAILABLE", f"transport error: {type(e).__name__}", retryable=True) from None
        return self._interpret(res)

    # ---- public API
    async def generate_json(self, system_prompt: str, user_message: str, schema: dict, *,
                            analysis_id: Optional[int] = None) -> tuple[str, dict]:
        """Returns (raw_model_text, meta). Raises LLMError (never anything provider-specific)."""
        if not self._cfg.api_key.strip() or not self._cfg.model.strip():
            raise LLMError("LLM_NOT_CONFIGURED", "missing API key or model")
        url = self._url()
        headers = {"Authorization": f"Bearer {self._cfg.api_key.strip()}", "Content-Type": "application/json"}

        mode = self._cfg.response_format if self._cfg.response_format in ("json_schema", "json_object", "none") \
            else "json_schema"
        fell_back = False
        failures = 0
        started = time.monotonic()
        while True:
            try:
                text, meta = await self._once(url, headers, self._body(system_prompt, user_message, schema, mode))
                latency = int((time.monotonic() - started) * 1000)
                meta.update({"mode": mode, "retries": failures, "latency_ms": latency})
                logger.info(f"Grok call ok analysis_id={analysis_id} model={meta['model']} mode={mode} "
                            f"retries={failures} latency_ms={latency}")
                return text, meta
            except LLMError as e:
                if e.code == "LLM_BAD_REQUEST" and mode == "json_schema" and not fell_back:
                    # Provider rejected the strict schema: retry once in plain JSON mode (we validate anyway).
                    fell_back, mode = True, "json_object"
                    logger.warning(f"Grok rejected json_schema format analysis_id={analysis_id}; "
                                   f"retrying with json_object ({self._redact(e.detail, 160)})")
                    continue
                failures += 1
                if e.retryable and failures <= self._cfg.max_retries:
                    delay = min(MAX_BACKOFF_SECONDS, e.retry_after if e.retry_after is not None
                                else 1.0 * (2 ** (failures - 1)))
                    logger.warning(f"Grok call failed analysis_id={analysis_id} code={e.code}; "
                                   f"retry {failures}/{self._cfg.max_retries} in {delay:.1f}s")
                    await self._sleep(delay)
                    continue
                logger.warning(f"Grok call failed analysis_id={analysis_id} code={e.code} "
                               f"detail={self._redact(e.detail)}")
                raise
