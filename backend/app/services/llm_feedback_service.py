"""
Glue between FastAPI and the LLM coaching engine.

 * reads settings (the Grok key is read here ONLY, from backend/.env, and handed to the client)
 * enforces who may generate feedback (owning player or admin) - anyone authenticated may read it,
   exactly like the existing /report endpoint
 * the engine itself (app/ai/llm/coaching_engine.py) holds all decision logic and is unit-tested
   without FastAPI/SQLAlchemy
"""
import asyncio

from sqlalchemy.orm import Session

from app.ai.llm.coaching_engine import CoachingEngine, CoachingPolicy
from app.ai.llm.grok_client import GrokClient, GrokConfig
from app.core.config import settings
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.analysis import Analysis
from app.models.player import Player
from app.models.user import User, UserRole
from app.models.video import Video
from app.services.llm_feedback_store import SqlAlchemyFeedbackStore


def build_policy() -> CoachingPolicy:
    # A GENERATING row older than (all attempts + margin) is treated as abandoned (e.g. server restart).
    stale = settings.XAI_TIMEOUT_SECONDS * (settings.XAI_MAX_RETRIES + 1) + 30
    return CoachingPolicy(
        configured=settings.llm_configured, model=settings.XAI_MODEL.strip(),
        retry_cooldown_seconds=settings.XAI_RETRY_COOLDOWN_SECONDS,
        max_attempts=settings.XAI_MAX_ATTEMPTS_PER_ANALYSIS, stale_after_seconds=stale)


def build_client() -> GrokClient:
    return GrokClient(GrokConfig(
        api_key=settings.XAI_API_KEY.get_secret_value(), model=settings.XAI_MODEL.strip(),
        base_url=settings.XAI_BASE_URL, timeout_seconds=settings.XAI_TIMEOUT_SECONDS,
        max_retries=settings.XAI_MAX_RETRIES, temperature=settings.xai_temperature,
        max_output_tokens=settings.XAI_MAX_OUTPUT_TOKENS, response_format=settings.XAI_RESPONSE_FORMAT))


def _engine(db: Session, client_factory=None) -> CoachingEngine:
    # Resolved at call time (not as a default argument) so tests can substitute a mocked client.
    store = SqlAlchemyFeedbackStore(db, low_confidence_threshold=settings.LOW_CONFIDENCE_THRESHOLD)
    return CoachingEngine(store, client_factory or build_client, build_policy())


def _load_analysis(db: Session, analysis_id: int) -> Analysis:
    analysis = db.get(Analysis, analysis_id)
    if analysis is None:
        raise NotFoundError("Analysis not found.")
    return analysis


def _authorize_generation(db: Session, analysis_id: int, user_id: int, role: UserRole) -> None:
    analysis = _load_analysis(db, analysis_id)
    if role == UserRole.ADMIN:
        return
    if role == UserRole.PLAYER:
        video = db.get(Video, analysis.video_id)
        player = db.get(Player, video.player_id) if video else None
        if player is not None and player.user_id == user_id:
            return
    raise ForbiddenError("Only the player who owns this analysis can generate AI coaching feedback.")


def get_coaching_state(db: Session, analysis_id: int, client_factory=None) -> dict:
    """Read-only: never calls the LLM."""
    _load_analysis(db, analysis_id)
    return _engine(db, client_factory).get_state(analysis_id)


async def generate_coaching(db: Session, analysis_id: int, user: User, client_factory=None) -> dict:
    """Generate (or return the cached/in-progress) coaching feedback for a completed analysis."""
    user_id, role = user.id, user.role            # read now, on the request thread
    await asyncio.to_thread(_authorize_generation, db, analysis_id, user_id, role)
    return await _engine(db, client_factory).generate(analysis_id)
