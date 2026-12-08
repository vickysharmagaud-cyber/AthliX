from pydantic import BaseModel
from typing import Optional


class PlayerProfileUpdate(BaseModel):
    age: Optional[int] = None
    city: Optional[str] = None
    batting_style: Optional[str] = None
    bowling_style: Optional[str] = None
    primary_role: Optional[str] = None
    bio: Optional[str] = None
    profile_photo_url: Optional[str] = None


class PlayerOut(BaseModel):
    id: int
    user_id: int
    name: Optional[str] = None
    age: Optional[int] = None
    city: Optional[str] = None
    batting_style: Optional[str] = None
    bowling_style: Optional[str] = None
    primary_role: Optional[str] = None
    profile_photo_url: Optional[str] = None
    bio: Optional[str] = None

    class Config:
        from_attributes = True
