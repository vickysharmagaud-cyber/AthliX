from datetime import datetime
from typing import Optional

from sqlalchemy import Integer, String, Text, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class AnalysisFeedback(Base, TimestampMixin):
    """
    AI coaching feedback for ONE completed analysis (at most one row per analysis).

    It is additive: it never touches the analyses/analysis_* tables, so the numerical scores stay
    exactly as the Python scoring engine produced them. status: GENERATING | READY | FAILED.
    The row doubles as the lock that prevents duplicate (paid) LLM calls for the same analysis.
    """
    __tablename__ = "analysis_feedback"
    __table_args__ = (UniqueConstraint("analysis_id", name="uq_analysis_feedback_analysis"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    source: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)       # llm | insufficient_evidence
    feedback_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    llm_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    prompt_version: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    input_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    error_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    generated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
