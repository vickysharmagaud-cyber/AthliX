"""Response schemas for AI coaching feedback (what the React app receives)."""
from typing import List, Optional

from pydantic import BaseModel


class EvidenceRef(BaseModel):
    key: str
    label: str
    value: Optional[float] = None
    unit: Optional[str] = None


class CoachingPoint(BaseModel):
    title: str
    explanation: str
    evidence: List[EvidenceRef] = []


class MeasurementNote(BaseModel):
    metric: EvidenceRef
    plain_language: str


class CoachingDrill(BaseModel):
    name: str
    purpose: str
    target_metric: EvidenceRef
    steps: List[str]
    reps_or_duration: str


class CoachingShot(BaseModel):
    label: Optional[str] = None
    confidence: Optional[float] = None
    reliable: bool
    explanation: str


class CoachingFeedback(BaseModel):
    shot: CoachingShot
    strengths: List[CoachingPoint] = []
    improvements: List[CoachingPoint] = []
    measurement_notes: List[MeasurementNote] = []
    drills: List[CoachingDrill] = []
    limitations: List[str] = []
    coaching_summary: str
    disclaimer: str


class CoachingError(BaseModel):
    code: str
    message: str


class CoachingResponse(BaseModel):
    """status: NOT_GENERATED | GENERATING | READY | FAILED | UNAVAILABLE (LLM not configured)."""
    analysis_id: int
    status: str
    configured: bool
    feedback: Optional[CoachingFeedback] = None
    error: Optional[CoachingError] = None
    generated_at: Optional[str] = None
    model: Optional[str] = None
    source: Optional[str] = None
