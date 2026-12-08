from pydantic import BaseModel
from typing import Optional


class DrillOut(BaseModel):
    id: int
    name: str
    description: str
    category: str
    target_metric: str
    difficulty: str
    duration_minutes: int
    instructions: str
    video_url: Optional[str]
    thumbnail_url: Optional[str]

    class Config:
        from_attributes = True


class PlayerDrillOut(BaseModel):
    id: int
    drill: DrillOut
    status: str
    progress: int
    reason: Optional[str]

    class Config:
        from_attributes = True


class DrillCompleteRequest(BaseModel):
    progress: int = 100
