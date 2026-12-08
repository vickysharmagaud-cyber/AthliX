from typing import Iterable

import jwt
from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.exceptions import AuthError, ForbiddenError
from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User, UserRole


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AuthError("Missing or invalid Authorization header.")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_token(token)
    except jwt.ExpiredSignatureError:
        raise AuthError("Access token has expired.")
    except jwt.PyJWTError:
        raise AuthError("Invalid access token.")

    if payload.get("type") != "access":
        raise AuthError("Provided token is not an access token.")

    user = db.get(User, int(payload["sub"]))
    if not user or not user.is_active:
        raise AuthError("User not found or inactive.")
    return user


def require_roles(*roles: Iterable[UserRole]):
    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise ForbiddenError(f"Role {user.role} is not permitted to access this resource.")
        return user
    return _checker
