import re

from pydantic import BaseModel, EmailStr, Field, model_validator
from typing import Literal, Optional

PHONE_RE = re.compile(r"^\+?[0-9]{7,15}$")


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, description="E.164-ish digits, e.g. +919876543210 or 9876543210")
    password: str = Field(min_length=8, max_length=128)
    role: Literal["PLAYER", "SCOUT"]  # ADMIN accounts are created via seed/admin only

    @model_validator(mode="after")
    def _require_one_identifier(self):
        if not self.email and not self.phone:
            raise ValueError("Either email or phone is required.")
        if self.phone and not PHONE_RE.match(self.phone):
            raise ValueError("Phone number must contain 7-15 digits, optionally starting with +.")
        return self


class LoginRequest(BaseModel):
    """identifier is an email OR a phone number — auth_service figures out which."""
    identifier: str = Field(min_length=3)
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class UserOut(BaseModel):
    id: int
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    role: str
    is_active: bool

    class Config:
        from_attributes = True
