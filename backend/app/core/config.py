"""
Centralized application configuration.
All environment-dependent values live here. Nothing else in the codebase
should read os.environ directly (see AGENT_INSTRUCTIONS #8).
"""
from functools import lru_cache
from typing import List

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "AthliX"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str = "mysql+pymysql://athlix_user:athlix_pass@localhost:3306/athlix"

    JWT_SECRET_KEY: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    CORS_ORIGINS: str = "http://localhost:5173"

    UPLOAD_DIR: str = "storage/videos"
    THUMBNAIL_DIR: str = "storage/thumbnails"
    MODEL_DIR: str = "../models"
    FEATURE_SCHEMA_VERSION: str = "1.0"

    MAX_VIDEO_SIZE_MB: int = 100
    MAX_VIDEO_DURATION_SECONDS: int = 30
    ALLOWED_VIDEO_TYPES: str = "video/mp4,video/quicktime,video/webm"

    POSE_MODEL: str = "full"  # full | heavy
    POSE_NUM_POSES: int = 1
    POSE_MIN_DETECTION_CONFIDENCE: float = 0.5
    POSE_MIN_PRESENCE_CONFIDENCE: float = 0.5
    POSE_MIN_TRACKING_CONFIDENCE: float = 0.5
    TARGET_FPS: int = 15

    MIN_VALID_FRAME_RATIO: float = 0.4
    LOW_CONFIDENCE_THRESHOLD: float = 0.55

    SCORE_WEIGHT_FOOTWORK: float = 0.30
    SCORE_WEIGHT_BAT_SWING: float = 0.30
    SCORE_WEIGHT_BALANCE: float = 0.20
    SCORE_WEIGHT_TIMING: float = 0.10
    SCORE_WEIGHT_HEAD_STABILITY: float = 0.10

    ENABLE_PROCESSED_VIDEO: bool = True
    ENABLE_DEMO_MODE: bool = False

    # --- Grok (xAI) AI coaching feedback -------------------------------------
    # The key lives ONLY in backend/.env (never sent to the browser, never logged).
    # SecretStr keeps it out of repr()/logs. XAI_MODEL has no hardcoded default on
    # purpose: set it to a model id from https://docs.x.ai/developers/models.
    LLM_FEEDBACK_ENABLED: bool = True
    XAI_API_KEY: SecretStr = SecretStr("")
    XAI_MODEL: str = ""
    XAI_BASE_URL: str = "https://api.x.ai/v1"
    XAI_TIMEOUT_SECONDS: float = 90.0
    XAI_MAX_RETRIES: int = 1
    XAI_TEMPERATURE: str = ""          # blank = do not send (some reasoning models ignore/reject it)
    XAI_MAX_OUTPUT_TOKENS: int = 6000  # reasoning tokens count towards this budget
    XAI_RESPONSE_FORMAT: str = "json_schema"  # json_schema | json_object | none
    XAI_RETRY_COOLDOWN_SECONDS: float = 10.0
    XAI_MAX_ATTEMPTS_PER_ANALYSIS: int = 5

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def allowed_video_types_list(self) -> List[str]:
        return [t.strip() for t in self.ALLOWED_VIDEO_TYPES.split(",") if t.strip()]

    @property
    def llm_configured(self) -> bool:
        """True only when the feature is enabled AND a key and model are set."""
        return bool(
            self.LLM_FEEDBACK_ENABLED
            and self.XAI_API_KEY.get_secret_value().strip()
            and self.XAI_MODEL.strip()
        )

    @property
    def xai_temperature(self) -> float | None:
        raw = (self.XAI_TEMPERATURE or "").strip()
        try:
            return float(raw) if raw else None
        except ValueError:
            return None

    @property
    def score_weights(self) -> dict:
        return {
            "footwork": self.SCORE_WEIGHT_FOOTWORK,
            "bat_swing": self.SCORE_WEIGHT_BAT_SWING,
            "balance": self.SCORE_WEIGHT_BALANCE,
            "timing": self.SCORE_WEIGHT_TIMING,
            "head_stability": self.SCORE_WEIGHT_HEAD_STABILITY,
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
