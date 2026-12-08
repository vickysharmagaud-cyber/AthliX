from pydantic import BaseModel
from typing import Optional


class PlayerPoolItem(BaseModel):
    player_id: int
    name: str
    age: Optional[int]
    city: Optional[str]
    primary_role: Optional[str]
    overall_score: Optional[float]
    batting_score: Optional[float]
    footwork_score: Optional[float]
    balance_score: Optional[float]
    latest_shot: Optional[str]
    last_analysis_at: Optional[str]
    is_shortlisted: bool = False


class ShortlistCreate(BaseModel):
    player_id: int
    priority: str = "MEDIUM"
    notes: Optional[str] = None


class ShortlistUpdate(BaseModel):
    priority: Optional[str] = None
    notes: Optional[str] = None


class ShortlistOut(BaseModel):
    id: int
    player_id: int
    player_name: str
    priority: str
    notes: Optional[str]
    created_at: str
