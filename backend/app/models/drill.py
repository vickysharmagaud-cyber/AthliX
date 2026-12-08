import enum
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, Integer, ForeignKey, Enum, Text, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class DrillCategory(str, enum.Enum):
    FOOTWORK = "FOOTWORK"
    BAT_SWING = "BAT_SWING"
    BALANCE = "BALANCE"
    TIMING = "TIMING"
    HEAD_STABILITY = "HEAD_STABILITY"
    SHOT_SPECIFIC = "SHOT_SPECIFIC"


class DrillDifficulty(str, enum.Enum):
    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE"
    ADVANCED = "ADVANCED"


class Drill(Base):
    __tablename__ = "drills"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[DrillCategory] = mapped_column(Enum(DrillCategory), nullable=False)
    target_metric: Mapped[str] = mapped_column(String(50), nullable=False)
    target_feature: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    difficulty: Mapped[DrillDifficulty] = mapped_column(Enum(DrillDifficulty), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    instructions: Mapped[str] = mapped_column(Text, nullable=False)
    video_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    player_drills = relationship("PlayerDrill", back_populates="drill")


class DrillStatus(str, enum.Enum):
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"


class PlayerDrill(Base):
    __tablename__ = "player_drills"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id", ondelete="CASCADE"), nullable=False)
    drill_id: Mapped[int] = mapped_column(ForeignKey("drills.id", ondelete="CASCADE"), nullable=False)
    analysis_id: Mapped[Optional[int]] = mapped_column(ForeignKey("analyses.id", ondelete="SET NULL"), nullable=True)
    reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[DrillStatus] = mapped_column(Enum(DrillStatus), default=DrillStatus.ASSIGNED, nullable=False)
    progress: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 0-100
    assigned_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    player = relationship("Player", back_populates="player_drills")
    drill = relationship("Drill", back_populates="player_drills")
    analysis = relationship("Analysis", back_populates="player_drills")
