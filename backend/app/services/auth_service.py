import jwt
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.core.exceptions import AuthError, ValidationError
from app.core.security import (
    hash_password, verify_password, create_access_token, create_refresh_token, decode_token,
)
from app.models.user import User, UserRole
from app.models.player import Player
from app.models.scout import Scout
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse


def register_user(db: Session, payload: RegisterRequest) -> User:
    if payload.email:
        if db.query(User).filter(User.email == payload.email).first():
            raise ValidationError("An account with this email already exists.", code="EMAIL_TAKEN")
    if payload.phone:
        if db.query(User).filter(User.phone == payload.phone).first():
            raise ValidationError("An account with this phone number already exists.", code="PHONE_TAKEN")

    user = User(
        name=payload.name,
        email=payload.email,
        phone=payload.phone,
        password_hash=hash_password(payload.password),
        role=UserRole(payload.role),
        is_active=True,
    )
    db.add(user)
    db.flush()  # get user.id before creating the child profile

    if user.role == UserRole.PLAYER:
        db.add(Player(user_id=user.id))
    elif user.role == UserRole.SCOUT:
        db.add(Scout(user_id=user.id))

    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, payload: LoginRequest) -> TokenResponse:
    identifier = payload.identifier.strip()
    user = db.query(User).filter(or_(User.email == identifier, User.phone == identifier)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise AuthError("Invalid credentials.", code="INVALID_CREDENTIALS")
    if not user.is_active:
        raise AuthError("This account has been disabled.", code="ACCOUNT_DISABLED")

    return TokenResponse(
        access_token=create_access_token(user.id, user.role.value),
        refresh_token=create_refresh_token(user.id, user.role.value),
    )


def refresh_access_token(db: Session, refresh_token: str) -> TokenResponse:
    try:
        payload = decode_token(refresh_token)
    except jwt.PyJWTError:
        raise AuthError("Invalid or expired refresh token.")
    if payload.get("type") != "refresh":
        raise AuthError("Provided token is not a refresh token.")

    user = db.get(User, int(payload["sub"]))
    if not user or not user.is_active:
        raise AuthError("User not found or inactive.")

    return TokenResponse(
        access_token=create_access_token(user.id, user.role.value),
        refresh_token=create_refresh_token(user.id, user.role.value),
    )
