"""
API tests for GET/POST /api/v1/analyses/{id}/coaching (FastAPI TestClient, SQLite, mocked Grok client).
Needs the full backend dependencies (the app imports OpenCV/XGBoost/SHAP); skipped otherwise.
"""
import pytest

for _mod in ("fastapi", "sqlalchemy", "pydantic_settings", "loguru", "jwt", "pwdlib", "cv2", "xgboost", "shap", "httpx"):
    pytest.importorskip(_mod)

from fastapi.testclient import TestClient  # noqa: E402
from pydantic import SecretStr  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import app.models  # noqa: E402,F401
from app.api.deps import get_current_user  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.user import UserRole  # noqa: E402
from app.services import llm_feedback_service  # noqa: E402
from llm_helpers import FakeClient, good_llm_output  # noqa: E402
from test_llm_feedback_db import make_user, seed_analysis  # noqa: E402

BASE = "/api/v1/analyses"


@pytest.fixture()
def env(monkeypatch):
    monkeypatch.setattr(settings, "LLM_FEEDBACK_ENABLED", True)
    monkeypatch.setattr(settings, "XAI_API_KEY", SecretStr("xai-test-key-not-real-1234"))
    monkeypatch.setattr(settings, "XAI_MODEL", "grok-test")
    monkeypatch.setattr(llm_feedback_service, "build_client", lambda: FakeClient(good_llm_output()))

    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False)()
    state = {"user": None}

    def _db():
        yield session

    app.dependency_overrides[get_db] = _db
    app.dependency_overrides[get_current_user] = lambda: state["user"]
    analysis_id, owner = seed_analysis(session)
    state["user"] = owner
    yield {"client": TestClient(app), "session": session, "analysis_id": analysis_id, "state": state, "owner": owner}
    app.dependency_overrides.clear()
    session.close()
    engine.dispose()


def test_get_before_generation_is_not_generated(env):
    r = env["client"].get(f"{BASE}/{env['analysis_id']}/coaching")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "NOT_GENERATED" and body["configured"] is True and body["feedback"] is None


def test_owner_can_generate_and_read_it_back(env):
    url = f"{BASE}/{env['analysis_id']}/coaching"
    r = env["client"].post(url)
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "READY" and body["source"] == "llm"
    fb = body["feedback"]
    assert {"shot", "strengths", "improvements", "measurement_notes", "drills", "limitations",
            "coaching_summary", "disclaimer"} <= set(fb)
    assert fb["strengths"][0]["evidence"][0]["key"] == "score.balance"
    again = env["client"].get(url).json()
    assert again["status"] == "READY" and again["feedback"] == fb


def test_repeated_post_does_not_regenerate(env, monkeypatch):
    calls = {"n": 0}

    def factory():
        calls["n"] += 1
        return FakeClient(good_llm_output())

    monkeypatch.setattr(llm_feedback_service, "build_client", factory)
    url = f"{BASE}/{env['analysis_id']}/coaching"
    env["client"].post(url)
    env["client"].post(url)
    assert calls["n"] == 1


def test_scout_can_read_but_not_generate(env):
    scout = make_user(env["session"], UserRole.SCOUT, "scout@test.dev")
    env["session"].commit()
    url = f"{BASE}/{env['analysis_id']}/coaching"
    env["client"].post(url)                                  # owner generates first
    env["state"]["user"] = scout
    assert env["client"].get(url).json()["status"] == "READY"
    denied = env["client"].post(url)
    assert denied.status_code == 403 and denied.json()["success"] is False
    assert denied.json()["error"]["code"] == "FORBIDDEN"


def test_unknown_analysis_returns_404_envelope(env):
    r = env["client"].get(f"{BASE}/424242/coaching")
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"
    assert env["client"].post(f"{BASE}/424242/coaching").status_code == 404


def test_missing_key_gives_unavailable_not_an_error(env, monkeypatch):
    monkeypatch.setattr(settings, "XAI_API_KEY", SecretStr(""))
    r = env["client"].post(f"{BASE}/{env['analysis_id']}/coaching")
    assert r.status_code == 200 and r.json()["status"] == "UNAVAILABLE"
    assert r.json()["error"]["code"] == "LLM_NOT_CONFIGURED"


def test_provider_failure_returns_safe_failed_state(env, monkeypatch):
    from app.ai.llm.errors import LLMError
    monkeypatch.setattr(llm_feedback_service, "build_client",
                        lambda: FakeClient(LLMError("LLM_RATE_LIMITED", "secret provider detail")))
    body = env["client"].post(f"{BASE}/{env['analysis_id']}/coaching").json()
    assert body["status"] == "FAILED" and body["error"]["code"] == "LLM_RATE_LIMITED"
    assert "secret" not in str(body) and "xai-" not in str(body)


def test_existing_report_endpoint_still_works(env):
    r = env["client"].get(f"{BASE}/{env['analysis_id']}/report")
    assert r.status_code == 200
    assert {"analysis_id", "scores", "shot", "strengths", "weaknesses", "shap", "recommendations"} <= set(r.json())


def test_unauthenticated_request_is_rejected(env):
    app.dependency_overrides.pop(get_current_user, None)      # use the real dependency
    r = env["client"].get(f"{BASE}/{env['analysis_id']}/coaching")
    assert r.status_code == 401
