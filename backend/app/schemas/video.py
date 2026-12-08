from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class VideoOut(BaseModel):
    id: int
    player_id: int
    original_filename: str
    duration_seconds: Optional[float]
    fps: Optional[float]
    frame_count: Optional[int]
    width: Optional[int]
    height: Optional[int]
    status: str
    uploaded_at: datetime

    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    video_id: int
    analysis_job_id: int
    status: str
