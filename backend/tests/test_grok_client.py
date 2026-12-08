"""GrokClient tests with a scripted fake transport. No network, no real API key."""
import asyncio


from app.ai.llm import grok_client
from app.ai.llm.errors import LLMError
from app.ai.llm.grok_client import GrokClient, GrokConfig, HttpResult, TransportError, TransportTimeout
from llm_helpers import FAKE_KEY, ScriptedPost, error_response, good_llm_output, ok_response

SCHEMA = {"type": "object", "properties": {}, "required": [], "additionalProperties": False}


def make_client(*script, sleeps=None, **cfg):
    sleeps = sleeps if sleeps is not None else []

    async def fake_sleep(s):
        sleeps.append(s)

    config = GrokConfig(api_key=cfg.pop("api_key", FAKE_KEY), model=cfg.pop("model", "grok-test"), **cfg)
    post = ScriptedPost(*script)
    return GrokClient(config, post=post, sleep=fake_sleep), post, sleeps


def run(client, analysis_id=7):
    return asyncio.run(client.generate_json("SYSTEM", "USER", SCHEMA, analysis_id=analysis_id))


def err_code(client):
    try:
        run(client)
    except LLMError as e:
        return e.code
    raise AssertionError("expected LLMError")


# ------------------------------------------------------------------ request / response shape
def test_success_extracts_message_text_after_reasoning_item():
    client, post, _ = make_client(ok_response(good_llm_output()))
    text, meta = run(client)
    assert '"coaching_summary"' in text
    assert meta["model"] == "grok-test" and meta["retries"] == 0 and meta["mode"] == "json_schema"


def test_request_uses_responses_api_with_strict_schema_and_no_storage():
    client, post, _ = make_client(ok_response(good_llm_output()))
    run(client)
    call = post.calls[0]
    body = call["body"]
    assert call["url"] == "https://api.x.ai/v1/responses"
    assert body["store"] is False and body["model"] == "grok-test"
    assert [m["role"] for m in body["input"]] == ["system", "user"]
    fmt = body["text"]["format"]
    assert fmt["type"] == "json_schema" and fmt["strict"] is True and fmt["schema"] == SCHEMA
    assert "temperature" not in body                      # only sent when explicitly configured
    assert call["headers"]["Authorization"] == f"Bearer {FAKE_KEY}"
    assert FAKE_KEY not in str(body)                      # the key is only ever in the header


def test_temperature_is_sent_only_when_configured():
    client, post, _ = make_client(ok_response(good_llm_output()), temperature=0.2)
    run(client)
    assert post.calls[0]["body"]["temperature"] == 0.2


# ------------------------------------------------------------------ configuration
def test_missing_api_key_never_calls_provider():
    client, post, _ = make_client(ok_response(good_llm_output()), api_key="  ")
    assert err_code(client) == "LLM_NOT_CONFIGURED" and post.calls == []


def test_missing_model_never_calls_provider():
    client, post, _ = make_client(ok_response(good_llm_output()), model="")
    assert err_code(client) == "LLM_NOT_CONFIGURED" and post.calls == []


def test_plain_http_to_remote_host_is_refused():
    client, post, _ = make_client(ok_response(good_llm_output()), base_url="http://api.example.com/v1")
    assert err_code(client) == "LLM_NOT_CONFIGURED" and post.calls == []


# ------------------------------------------------------------------ retries & provider errors
def test_timeout_then_success_retries_once():
    client, post, sleeps = make_client(TransportTimeout("t"), ok_response(good_llm_output()))
    _, meta = run(client)
    assert len(post.calls) == 2 and meta["retries"] == 1 and sleeps == [1.0]


def test_timeout_exhausts_retries():
    client, post, _ = make_client(TransportTimeout("t"), max_retries=1)
    assert err_code(client) == "LLM_TIMEOUT" and len(post.calls) == 2


def test_network_error_is_unavailable():
    client, post, _ = make_client(TransportError("ConnectError"), max_retries=0)
    assert err_code(client) == "LLM_UNAVAILABLE" and len(post.calls) == 1


def test_auth_failure_is_not_retried():
    client, post, _ = make_client(error_response(401))
    assert err_code(client) == "LLM_AUTH_FAILED" and len(post.calls) == 1


def test_forbidden_is_auth_failed():
    client, _, _ = make_client(error_response(403))
    assert err_code(client) == "LLM_AUTH_FAILED"


def test_rate_limit_honours_retry_after_then_succeeds():
    client, post, sleeps = make_client(error_response(429, {"retry-after": "2"}), ok_response(good_llm_output()))
    run(client)
    assert sleeps == [2.0] and len(post.calls) == 2


def test_rate_limit_exhausted():
    client, post, _ = make_client(error_response(429), max_retries=1)
    assert err_code(client) == "LLM_RATE_LIMITED" and len(post.calls) == 2


def test_server_error_exhausted():
    client, post, _ = make_client(error_response(503), max_retries=1)
    assert err_code(client) == "LLM_UNAVAILABLE" and len(post.calls) == 2


def test_unknown_model_is_reported_as_configuration_problem():
    client, _, _ = make_client(error_response(404))
    assert err_code(client) == "LLM_MODEL_NOT_FOUND"


def test_rejected_schema_falls_back_to_json_object_once():
    client, post, _ = make_client(error_response(400), ok_response(good_llm_output()))
    _, meta = run(client)
    assert [c["body"]["text"]["format"]["type"] for c in post.calls] == ["json_schema", "json_object"]
    assert meta["mode"] == "json_object"


def test_bad_request_in_json_object_mode_is_final():
    client, post, _ = make_client(error_response(400))
    assert err_code(client) == "LLM_BAD_REQUEST" and len(post.calls) == 2


# ------------------------------------------------------------------ malformed provider replies
def test_non_json_200_is_bad_response():
    client, _, _ = make_client(HttpResult(200, None, "<html>oops</html>"))
    assert err_code(client) == "LLM_BAD_RESPONSE"


def test_incomplete_response_is_bad_response():
    client, _, _ = make_client(HttpResult(200, {"status": "incomplete", "incomplete_details": {"reason": "max_output_tokens"},
                                                "output": []}))
    assert err_code(client) == "LLM_BAD_RESPONSE"


def test_response_without_message_is_bad_response():
    client, _, _ = make_client(HttpResult(200, {"status": "completed", "output": [{"type": "reasoning"}]}))
    assert err_code(client) == "LLM_BAD_RESPONSE"


def test_refusal_is_reported():
    client, _, _ = make_client(HttpResult(200, {"status": "completed", "output": [
        {"type": "message", "content": [{"type": "refusal", "refusal": "no"}]}]}))
    assert err_code(client) == "LLM_REFUSED"


# ------------------------------------------------------------------ secrets
def test_config_repr_hides_the_key():
    cfg = GrokConfig(api_key=FAKE_KEY, model="m")
    assert FAKE_KEY not in repr(cfg) and "xai-" not in repr(cfg)


class _Recorder:
    def __init__(self):
        self.lines = []

    def _rec(self, msg, *a, **k):
        self.lines.append(str(msg))

    info = warning = error = exception = _rec


def test_key_never_reaches_logs_or_error_messages():
    leaky = HttpResult(503, {"error": "x"}, f"upstream said: Authorization: Bearer {FAKE_KEY} was bad key {FAKE_KEY}")
    client, _, _ = make_client(leaky, max_retries=1)
    rec, original = _Recorder(), grok_client.logger
    grok_client.logger = rec
    try:
        try:
            run(client)
        except LLMError as e:
            assert FAKE_KEY not in str(e) and FAKE_KEY not in e.detail and FAKE_KEY not in e.user_message
    finally:
        grok_client.logger = original
    assert rec.lines, "expected diagnostics to be logged"
    assert all(FAKE_KEY not in line for line in rec.lines)


def test_user_messages_never_include_provider_detail():
    for status in (401, 404, 429, 500):
        client, _, _ = make_client(error_response(status), max_retries=0)
        try:
            run(client)
        except LLMError as e:
            assert "boom" not in e.user_message and str(status) not in e.user_message
