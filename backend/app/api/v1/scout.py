from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import require_roles
from app.models.user import User, UserRole
from app.schemas.scout import PlayerPoolItem, ShortlistCreate, ShortlistUpdate, ShortlistOut
from app.services import scout_service, player_service, feedback_service

router = APIRouter(prefix="/scout", tags=["scout"])


@router.get("/players", response_model=list[PlayerPoolItem])
def player_pool(
    name: Optional[str] = None, city: Optional[str] = None, role: Optional[str] = None,
    min_score: Optional[float] = Query(None), max_score: Optional[float] = Query(None),
    shot_type: Optional[str] = None,
    db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.SCOUT)),
):
    scout = scout_service.get_scout_by_user_id(db, user.id)
    return scout_service.search_player_pool(
        db, scout.id, name=name, city=city, role=role, min_score=min_score, max_score=max_score, shot_type=shot_type,
    )


@router.get("/players/{player_id}")
def player_details(player_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.SCOUT))):
    player = player_service.get_player_by_id(db, player_id)
    history = player_service.get_player_history(db, player_id, limit=20)
    latest_report = feedback_service.build_report(db, history[0].id) if history else None
    return {
        "player": {
            "id": player.id, "name": player.user.name, "city": player.city, "age": player.age,
            "primary_role": player.primary_role, "bio": player.bio,
        },
        "history": [
            {"analysis_id": a.id, "created_at": a.created_at.isoformat(), "overall_score": a.overall_score,
             "predicted_shot": a.predicted_shot}
            for a in history
        ],
        "latest_report": latest_report,
    }


@router.get("/filters")
def get_filters():
    return {
        "roles": ["Batsman", "Bowler", "All-rounder", "Wicketkeeper"],
        "shot_types": ["Cover Drive", "Straight Drive", "Defensive Shot", "Pull Shot", "Cut Shot", "Hook Shot"],
    }


@router.get("/shortlist", response_model=list[ShortlistOut])
def get_shortlist(db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.SCOUT))):
    scout = scout_service.get_scout_by_user_id(db, user.id)
    return scout_service.get_shortlist(db, scout.id)


@router.post("/shortlist", response_model=ShortlistOut, status_code=201)
def create_shortlist(
    payload: ShortlistCreate, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.SCOUT))
):
    scout = scout_service.get_scout_by_user_id(db, user.id)
    entry = scout_service.add_to_shortlist(db, scout.id, payload.player_id, payload.priority, payload.notes)
    player = player_service.get_player_by_id(db, payload.player_id)
    return ShortlistOut(
        id=entry.id, player_id=entry.player_id, player_name=player.user.name,
        priority=entry.priority.value, notes=entry.notes, created_at=entry.created_at.isoformat(),
    )


@router.put("/shortlist/{shortlist_id}", response_model=ShortlistOut)
def update_shortlist(
    shortlist_id: int, payload: ShortlistUpdate,
    db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.SCOUT)),
):
    scout = scout_service.get_scout_by_user_id(db, user.id)
    entry = scout_service.update_shortlist(db, scout.id, shortlist_id, payload.priority, payload.notes)
    player = player_service.get_player_by_id(db, entry.player_id)
    return ShortlistOut(
        id=entry.id, player_id=entry.player_id, player_name=player.user.name,
        priority=entry.priority.value, notes=entry.notes, created_at=entry.created_at.isoformat(),
    )


@router.delete("/shortlist/{shortlist_id}", status_code=204)
def delete_shortlist(shortlist_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.SCOUT))):
    scout = scout_service.get_scout_by_user_id(db, user.id)
    scout_service.remove_from_shortlist(db, scout.id, shortlist_id)
