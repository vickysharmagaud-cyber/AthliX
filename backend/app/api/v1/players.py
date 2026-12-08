from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user, require_roles
from app.models.user import User, UserRole
from app.schemas.player import PlayerOut, PlayerProfileUpdate
from app.services import player_service

router = APIRouter(prefix="/players", tags=["players"])


def _to_out(player, user: User) -> dict:
    return {
        "id": player.id, "user_id": player.user_id, "name": user.name, "age": player.age,
        "city": player.city, "batting_style": player.batting_style, "bowling_style": player.bowling_style,
        "primary_role": player.primary_role, "profile_photo_url": player.profile_photo_url, "bio": player.bio,
    }


@router.get("/me", response_model=PlayerOut)
def get_my_profile(db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER))):
    player = player_service.get_player_by_user_id(db, user.id)
    return _to_out(player, user)


@router.put("/me", response_model=PlayerOut)
def update_my_profile(
    payload: PlayerProfileUpdate, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER))
):
    player = player_service.get_player_by_user_id(db, user.id)
    player = player_service.update_player_profile(db, player, payload)
    return _to_out(player, user)


@router.get("/me/dashboard")
def get_my_dashboard(db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER))):
    player = player_service.get_player_by_user_id(db, user.id)
    latest = player_service.get_latest_analysis(db, player.id)
    history = player_service.get_player_history(db, player.id, limit=10)
    return {
        "player": _to_out(player, user),
        "latest_analysis_id": latest.id if latest else None,
        "history_count": len(history),
        "score_trend": [
            {"date": a.created_at.isoformat(), "overall": a.overall_score} for a in reversed(history)
        ],
    }


@router.get("/me/history")
def get_my_history(db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER))):
    player = player_service.get_player_by_user_id(db, user.id)
    history = player_service.get_player_history(db, player.id, limit=50)
    return [
        {
            "analysis_id": a.id, "video_id": a.video_id, "created_at": a.created_at.isoformat(),
            "predicted_shot": a.predicted_shot, "overall_score": a.overall_score,
            "footwork_score": a.footwork_score, "bat_swing_score": a.bat_swing_score, "balance_score": a.balance_score,
        }
        for a in history
    ]


@router.get("/{player_id}", response_model=PlayerOut)
def get_player_public(player_id: int, db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    player = player_service.get_player_by_id(db, player_id)
    return _to_out(player, player.user)


@router.get("/{player_id}/analyses")
def get_player_analyses(player_id: int, db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    history = player_service.get_player_history(db, player_id, limit=50)
    return [
        {"analysis_id": a.id, "created_at": a.created_at.isoformat(), "overall_score": a.overall_score,
         "predicted_shot": a.predicted_shot}
        for a in history
    ]
