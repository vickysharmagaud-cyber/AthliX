"""
DB-backed tests for AI coaching feedback (SQLite in memory + mocked Grok client).
Requires the backend dependencies (pip install -r requirements.txt); skipped otherwise.
"""
import asyncio
from datetime import timedelta

import pytest

pytest.importorskip("sqlalchemy")
pytest.importorskip("pydantic_settings")
pytest.importorskip("fastapi")
pytest.importorskip("loguru")

from pydantic import SecretStr  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import app.models  # noqa: E402,F401  (registers every table on Base.metadata)
from app.ai.llm.coaching_engine import utcnow  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.exceptions import ForbiddenError, NotFoundError  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.models.analysis import Analysis, AnalysisFeature, AnalysisShap, FeatureGroup  # noqa: E402
from app.models.analysis_feedback import AnalysisFeedback  # noqa: E402
from app.models.player import Player  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402
from app.models.video import Video, VideoStatus  # noqa: E402
from app.services import feedback_service, llm_feedback_service  # noqa: E402
from app.services.llm_feedback_store import SqlAlchemyFeedbackStore  # noqa: E402
from app.ai.llm.errors import LLMError  # noqa: E402
from llm_helpers import FakeClient, good_llm_output  # noqa: E402

REPORT_KEYS = {"analysis_id", "video_id", "status", "shot", "scores", "quality", "strengths", "weaknesses",
               "shap", "recommendations", "model", "created_at"}


@pytest.fixture()
def db():
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False)()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture()
def llm_on(monkeypatch):
    monkeypatch.setattr(settings, "LLM_FEEDBACK_ENABLED", True)
    monkeypatch.setattr(settings, "XAI_API_KEY", SecretStr("xai-test-key-not-real-1234"))
    monkeypatch.setattr(settings, "XAI_MODEL", "grok-test")
    monkeypatch.setattr(settings, "XAI_RETRY_COOLDOWN_SECONDS", 0.0)


def make_user(db, role, email):
    user = User(name=email.split("@")[0], email=email, password_hash="x", role=role)
    db.add(user)
    db.flush()
    return user


def seed_analysis(db, *, shot="Cover Drive", confidence=0.84, scores=None, with_features=True):
    owner = make_user(db, UserRole.PLAYER, "owner@test.dev")
    player = Player(user_id=owner.id, batting_style="right-hand", primary_role="Batsman")
    db.add(player)
    db.flush()
    video = Video(player_id=player.id, original_filename="v.mp4", storage_key="original/x.mp4",
                  mime_type="video/mp4", file_size=10, status=VideoStatus.READY)
    db.add(video)
    db.flush()
    s = scores or {"overall": 71.5, "footwork": 58.2, "bat_swing": 78.0, "balance": 88.4, "timing": 70.0,
                   "head_stability": 82.0}
    analysis = Analysis(video_id=video.id, predicted_shot=shot, shot_confidence=confidence,
                        overall_score=s["overall"], footwork_score=s["footwork"], bat_swing_score=s["bat_swing"],
                        balance_score=s["balance"], timing_score=s["timing"], head_stability_score=s["head_stability"],
                        rating="HIGH", pose_quality_score=0.93)
    db.add(analysis)
    db.flush()
    if with_features:
        for name, value in {"stride_length_mean": 0.312, "head_displacement_mean": 0.081}.items():
            db.add(AnalysisFeature(analysis_id=analysis.id, feature_name=name, feature_value=value,
                                   feature_group=FeatureGroup.FOOTWORK, schema_version="1.0"))
        db.add(AnalysisShap(analysis_id=analysis.id, model_name="footwork", feature_name="stride_length_mean",
                            feature_value=0.312, shap_value=-0.12, impact="negative", rank=1))
        db.add(AnalysisShap(analysis_id=analysis.id, model_name="balance", feature_name="head_displacement_mean",
                            feature_value=0.081, shap_value=0.18, impact="positive", rank=2))
    db.commit()
    return analysis.id, owner


def gen(db, analysis_id, user, client):
    return asyncio.run(llm_feedback_service.generate_coaching(db, analysis_id, user, lambda: client))


def score_snapshot(db, analysis_id):
    db.expire_all()
    a = db.get(Analysis, analysis_id)
    return (a.overall_score, a.footwork_score, a.bat_swing_score, a.balance_score, a.timing_score,
            a.head_stability_score, a.predicted_shot, a.shot_confidence, a.rating, a.pose_quality_score)


# ------------------------------------------------------------------ happy path
def test_generation_is_persisted_and_cached(db, llm_on):
    aid, owner = seed_analysis(db)
    client = FakeClient(good_llm_output())
    first = gen(db, aid, owner, client)
    assert first["status"] == "READY" and first["source"] == "llm"
    row = db.query(AnalysisFeedback).filter_by(analysis_id=aid).one()
    assert row.status == "READY" and row.attempts == 1 and row.llm_model == "grok-test" and row.input_hash

    second = gen(db, aid, owner, client)
    assert client.calls == 1 and second["feedback"] == first["feedback"]
    assert llm_feedback_service.get_coaching_state(db, aid)["status"] == "READY"


def test_numerical_scores_are_untouched(db, llm_on):
    aid, owner = seed_analysis(db)
    before = score_snapshot(db, aid)
    n_features = db.query(AnalysisFeature).count()
    n_shap = db.query(AnalysisShap).count()
    gen(db, aid, owner, FakeClient(good_llm_output()))
    assert score_snapshot(db, aid) == before
    assert db.query(AnalysisFeature).count() == n_features and db.query(AnalysisShap).count() == n_shap


def test_existing_report_contract_is_unchanged(db, llm_on):
    aid, owner = seed_analysis(db)
    before = feedback_service.build_report(db, aid)
    gen(db, aid, owner, FakeClient(good_llm_output()))
    after = feedback_service.build_report(db, aid)
    assert set(before) == REPORT_KEYS and before == after


def test_snapshot_reads_stored_values(db):
    aid, _ = seed_analysis(db)
    snap = SqlAlchemyFeedbackStore(db, 0.55).load_snapshot(aid)
    assert snap["scores"]["footwork"] == 58.2 and snap["features"]["stride_length_mean"] == 0.312
    assert [r["feature"] for r in snap["shap"]] == ["stride_length_mean", "head_displacement_mean"]
    assert snap["rule_weaknesses"] and snap["player_context"]["primary_role"] == "Batsman"


# ------------------------------------------------------------------ configuration / errors
def test_missing_api_key_is_reported_and_no_row_is_created(db, monkeypatch):
    monkeypatch.setattr(settings, "XAI_API_KEY", SecretStr(""))
    aid, owner = seed_analysis(db)
    client = FakeClient(good_llm_output())
    res = gen(db, aid, owner, client)
    assert res["status"] == "UNAVAILABLE" and res["error"]["code"] == "LLM_NOT_CONFIGURED"
    assert client.calls == 0 and db.query(AnalysisFeedback).count() == 0
    assert llm_feedback_service.get_coaching_state(db, aid)["status"] == "UNAVAILABLE"


def test_provider_failure_is_stored_then_retry_succeeds(db, llm_on):
    aid, owner = seed_analysis(db)
    client = FakeClient(LLMError("LLM_TIMEOUT", "slow", retryable=True))
    failed = gen(db, aid, owner, client)
    assert failed["status"] == "FAILED" and failed["error"]["code"] == "LLM_TIMEOUT"
    assert db.query(AnalysisFeedback).filter_by(analysis_id=aid).one().status == "FAILED"

    client.text = good_llm_output()
    ok = gen(db, aid, owner, client)
    row = db.query(AnalysisFeedback).filter_by(analysis_id=aid).one()
    assert ok["status"] == "READY" and row.attempts == 2 and row.error_code is None


def test_malformed_model_output_is_failed_not_saved_as_feedback(db, llm_on):
    aid, owner = seed_analysis(db)
    res = gen(db, aid, owner, FakeClient("{not json"))
    row = db.query(AnalysisFeedback).filter_by(analysis_id=aid).one()
    assert res["status"] == "FAILED" and row.feedback_json is None


def test_low_confidence_shot_is_uncertain(db, llm_on):
    aid, owner = seed_analysis(db, shot=None, confidence=0.3)
    out = good_llm_output()
    out["shot_explanation"] = "A cover drive."
    res = gen(db, aid, owner, FakeClient(out))
    assert res["feedback"]["shot"]["reliable"] is False and res["feedback"]["shot"]["label"] is None


def test_no_scores_means_limitation_not_a_guess(db, llm_on):
    none = {k: None for k in ["overall", "footwork", "bat_swing", "balance", "timing", "head_stability"]}
    aid, owner = seed_analysis(db, scores=none, with_features=False)
    client = FakeClient(good_llm_output())
    res = gen(db, aid, owner, client)
    assert res["source"] == "insufficient_evidence" and client.calls == 0 and res["feedback"]["drills"] == []


# ------------------------------------------------------------------ authorization
def test_other_player_and_scout_cannot_generate_but_admin_can(db, llm_on):
    aid, owner = seed_analysis(db)
    other = make_user(db, UserRole.PLAYER, "other@test.dev")
    scout = make_user(db, UserRole.SCOUT, "scout@test.dev")
    admin = make_user(db, UserRole.ADMIN, "admin@test.dev")
    db.commit()
    client = FakeClient(good_llm_output())
    for intruder in (other, scout):
        with pytest.raises(ForbiddenError):
            gen(db, aid, intruder, client)
    assert client.calls == 0
    assert gen(db, aid, admin, client)["status"] == "READY"


def test_unknown_analysis_is_not_found(db, llm_on):
    _, owner = seed_analysis(db)
    with pytest.raises(NotFoundError):
        gen(db, 99999, owner, FakeClient(good_llm_output()))
    with pytest.raises(NotFoundError):
        llm_feedback_service.get_coaching_state(db, 99999)


# ------------------------------------------------------------------ store claim semantics
def test_claim_is_exclusive(db):
    aid, _ = seed_analysis(db)
    store = SqlAlchemyFeedbackStore(db)
    now = utcnow()
    first = store.try_claim(aid, now, now - timedelta(seconds=60))
    assert first is not None and first.status == "GENERATING" and first.attempts == 1
    assert store.try_claim(aid, now, now - timedelta(seconds=60)) is None       # already claimed


def test_abandoned_claim_can_be_taken_over(db):
    aid, _ = seed_analysis(db)
    store = SqlAlchemyFeedbackStore(db)
    old = utcnow() - timedelta(minutes=10)
    assert store.try_claim(aid, old, old - timedelta(seconds=60)) is not None
    now = utcnow()
    taken = store.try_claim(aid, now, now - timedelta(seconds=60))              # stale -> reclaimable
    assert taken is not None and taken.attempts == 2


def test_ready_feedback_cannot_be_reclaimed(db):
    aid, _ = seed_analysis(db)
    store = SqlAlchemyFeedbackStore(db)
    now = utcnow()
    store.try_claim(aid, now, now)
    store.save_result(aid, status="READY", source="llm", feedback={"x": 1}, llm_model="m", error_code=None,
                      error_message=None, input_hash="h", prompt_version="1")
    assert store.try_claim(aid, now, now + timedelta(hours=1)) is None
    assert store.get(aid).feedback == {"x": 1}
