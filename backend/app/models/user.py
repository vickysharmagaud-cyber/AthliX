import enum
from typing import Optional

from sqlalchemy import String, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class UserRole(str, enum.Enum):
    PLAYER = "PLAYER"
    SCOUT = "SCOUT"
    ADMIN = "ADMIN"


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    # Either identifier may be used to authenticate; at least one is required
    # (enforced in the RegisterRequest schema) and both are optional at the
    # column level so existing rows created with only the other one stay valid.
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, index=True, nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), unique=True, index=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    player = relationship("Player", back_populates="user", uselist=False, cascade="all, delete-orphan")
    scout = relationship("Scout", back_populates="user", uselist=False, cascade="all, delete-orphan")
