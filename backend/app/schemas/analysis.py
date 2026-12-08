from pydantic import BaseModel
from typing import Optional, List


class ShotOut(BaseModel):
    label: Optional[str]
    confidence: Optional[float]


class ScoresOut(BaseModel):
    overall: Optional[float]
    footwork: Optional[float]
    bat_swing: Optional[float]
    balance: Optional[float]
    timing: Optional[float]
    head_stability: Optional[float]


class QualityOut(BaseModel):
    pose_quality: Optional[float]
    analysis_reliability: Optional[str]


class ShapItem(BaseModel):
    feature: str
    value: float
    shap_value: float
    impact: str


class ShapOut(BaseModel):
    positive: List[ShapItem]
    negative: List[ShapItem]


class DrillRecommendationOut(BaseModel):
    drill_id: int
    name: str
    reason: Optional[str]
    target_feature: Optional[str]
    difficulty: str
    duration_minutes: int


class ModelInfoOut(BaseModel):
    version: Optional[str]
    is_demo: bool = False


class AnalysisStatusOut(BaseModel):
    analysis_job_id: int
    video_id: int
    status: str
    current_stage: str
    progress: int
    error_message: Optional[str] = None
    analysis_id: Optional[int] = None


class AnalysisReportOut(BaseModel):
    analysis_id: int
    video_id: int
    status: str
    shot: ShotOut
    scores: ScoresOut
    quality: QualityOut
    strengths: List[str]
    weaknesses: List[str]
    shap: ShapOut
    recommendations: List[DrillRecommendationOut]
    model: ModelInfoOut
    created_at: str
