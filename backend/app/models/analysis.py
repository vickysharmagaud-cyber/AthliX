import enum
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, Integer, Float, ForeignKey, Enum, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class JobStatus(str, enum.Enum):
    QUEUED = "QUEUED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class JobStage(str, enum.Enum):
    UPLOADED = "UPLOADED"
    VALIDATING = "VALIDATING"
    EXTRACTING_POSE = "EXTRACTING_POSE"
    EXTRACTING_FEATURES = "EXTRACTING_FEATURES"
    RUNNING_ML = "RUNNING_ML"
    GENERATING_EXPLANATION = "GENERATING_EXPLANATION"
    GENERATING_FEEDBACK = "GENERATING_FEEDBACK"
    SAVING_RESULTS = "SAVING_RESULTS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[JobStatus] = mapped_column(Enum(JobStatus), default=JobStatus.QUEUED, nullable=False)
    current_stage: Mapped[JobStage] = mapped_column(Enum(JobStage), default=JobStage.UPLOADED, nullable=False)
    progress: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    video = relationship("Video", back_populates="analysis_jobs")


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id", ondelete="CASCADE"), nullable=False)
    model_version_id: Mapped[Optional[int]] = mapped_column(ForeignKey("model_versions.id"), nullable=True)

    predicted_shot: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    shot_confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    overall_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    footwork_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bat_swing_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    balance_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    timing_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    head_stability_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    rating: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)  # HIGH/MEDIUM/LOW reliability
    pose_quality_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    is_demo: Mapped[bool] = mapped_column(default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    video = relationship("Video", back_populates="analyses")
    model_version = relationship("ModelVersion")
    metrics = relationship("AnalysisMetric", back_populates="analysis", cascade="all, delete-orphan")
    features = relationship("AnalysisFeature", back_populates="analysis", cascade="all, delete-orphan")
    shap_values = relationship("AnalysisShap", back_populates="analysis", cascade="all, delete-orphan")
    player_drills = relationship("PlayerDrill", back_populates="analysis")


class AnalysisMetric(Base):
    __tablename__ = "analysis_metrics"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    metric_name: Mapped[str] = mapped_column(String(100), nullable=False)
    metric_value: Mapped[float] = mapped_column(Float, nullable=False)
    metric_unit: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    analysis = relationship("Analysis", back_populates="metrics")


class FeatureGroup(str, enum.Enum):
    ANGLE = "ANGLE"
    FOOTWORK = "FOOTWORK"
    BALANCE = "BALANCE"
    SWING = "SWING"
    TIMING = "TIMING"
    HEAD_STABILITY = "HEAD_STABILITY"
    TEMPORAL = "TEMPORAL"


class AnalysisFeature(Base):
    __tablename__ = "analysis_features"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    feature_name: Mapped[str] = mapped_column(String(100), nullable=False)
    feature_value: Mapped[float] = mapped_column(Float, nullable=False)
    feature_group: Mapped[FeatureGroup] = mapped_column(Enum(FeatureGroup), nullable=False)
    schema_version: Mapped[str] = mapped_column(String(20), nullable=False)

    analysis = relationship("Analysis", back_populates="features")


class AnalysisShap(Base):
    __tablename__ = "analysis_shap"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    model_name: Mapped[str] = mapped_column(String(50), nullable=False)
    feature_name: Mapped[str] = mapped_column(String(100), nullable=False)
    feature_value: Mapped[float] = mapped_column(Float, nullable=False)
    shap_value: Mapped[float] = mapped_column(Float, nullable=False)
    impact: Mapped[str] = mapped_column(String(10), nullable=False)  # positive | negative
    rank: Mapped[int] = mapped_column(Integer, nullable=False)

    analysis = relationship("Analysis", back_populates="shap_values")
