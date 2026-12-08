from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.exceptions import NotFoundError
from app.models.player import Player
from app.models.user import User
from app.models.analysis import Analysis
from app.models.video import Video
from app.schemas.player import PlayerProfileUpdate


def get_player_by_user_id(db: Session, user_id: int) -> Player:
    player = db.query(Player).filter(Player.user_id == user_id).first()
    if not player:
        raise NotFoundError("Player profile not found.")
    return player


def get_player_by_id(db: Session, player_id: int) -> Player:
    player = db.get(Player, player_id)
    if not player:
        raise NotFoundError("Player not found.")
    return player


def update_player_profile(db: Session, player: Player, payload: PlayerProfileUpdate) -> Player:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(player, field, value)
    db.commit()
    db.refresh(player)
    return player


def get_latest_analysis(db: Session, player_id: int) -> Analysis | None:
    return (
        db.query(Analysis)
        .join(Video, Analysis.video_id == Video.id)
        .filter(Video.player_id == player_id)
        .order_by(desc(Analysis.created_at))
        .first()
    )


def get_player_history(db: Session, player_id: int, limit: int = 20) -> list[Analysis]:
    return (
        db.query(Analysis)
        .join(Video, Analysis.video_id == Video.id)
        .filter(Video.player_id == player_id)
        .order_by(desc(Analysis.created_at))
        .limit(limit)
        .all()
    )
