from typing import Optional

from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Player(Base, TimestampMixin):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    batting_style: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    bowling_style: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    primary_role: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    profile_photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    user = relationship("User", back_populates="player")
    videos = relationship("Video", back_populates="player", cascade="all, delete-orphan")
    player_drills = relationship("PlayerDrill", back_populates="player", cascade="all, delete-orphan")
    shortlisted_by = relationship("Shortlist", back_populates="player", cascade="all, delete-orphan")
