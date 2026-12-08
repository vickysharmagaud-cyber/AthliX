"""
Import every model module here so Alembic's autogenerate and Base.metadata
can discover all tables in one place.
"""
from app.models.user import User, UserRole  # noqa
from app.models.player import Player  # noqa
from app.models.scout import Scout  # noqa
from app.models.video import Video, VideoStatus  # noqa
from app.models.analysis import (  # noqa
    AnalysisJob, JobStatus, JobStage,
    Analysis, AnalysisMetric, AnalysisFeature, FeatureGroup, AnalysisShap,
)
from app.models.drill import Drill, DrillCategory, DrillDifficulty, PlayerDrill, DrillStatus  # noqa
from app.models.shortlist import Shortlist, Priority  # noqa
from app.models.model_version import ModelVersion  # noqa
from app.models.audit_log import AuditLog  # noqa
from app.models.analysis_feedback import AnalysisFeedback  # noqa
