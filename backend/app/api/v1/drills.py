from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.exceptions import NotFoundError, ForbiddenError
from app.api.deps import require_roles
from app.models.user import User, UserRole
from app.models.drill import Drill, PlayerDrill, DrillStatus
from app.schemas.drill import DrillOut, PlayerDrillOut, DrillCompleteRequest
from app.services import player_service

router = APIRouter(prefix="/drills", tags=["drills"])


@router.get("", response_model=list[DrillOut])
def list_drills(db: Session = Depends(get_db)):
    return db.query(Drill).filter(Drill.is_active.is_(True)).all()


@router.get("/recommended", response_model=list[PlayerDrillOut])
def recommended_drills(db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER))):
    player = player_service.get_player_by_user_id(db, user.id)
    rows = (
        db.query(PlayerDrill)
        .filter(PlayerDrill.player_id == player.id, PlayerDrill.status != DrillStatus.COMPLETED)
        .order_by(PlayerDrill.assigned_at.desc())
        .all()
    )
    return rows


@router.get("/{drill_id}", response_model=DrillOut)
def get_drill(drill_id: int, db: Session = Depends(get_db)):
    drill = db.get(Drill, drill_id)
    if not drill:
        raise NotFoundError("Drill not found.")
    return drill


@router.post("/{drill_id}/complete")
def complete_drill(
    drill_id: int, payload: DrillCompleteRequest,
    db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER)),
):
    player = player_service.get_player_by_user_id(db, user.id)
    pd = (
        db.query(PlayerDrill)
        .filter(PlayerDrill.player_id == player.id, PlayerDrill.drill_id == drill_id)
        .order_by(PlayerDrill.assigned_at.desc())
        .first()
    )
    if not pd:
        raise NotFoundError("This drill has not been assigned to you.")
    pd.progress = max(0, min(100, payload.progress))
    if pd.progress >= 100:
        pd.status = DrillStatus.COMPLETED
        pd.completed_at = datetime.now(timezone.utc)
    else:
        pd.status = DrillStatus.IN_PROGRESS
    db.commit()
    return {"success": True, "progress": pd.progress, "status": pd.status.value}


@router.get("/me/all", response_model=list[PlayerDrillOut])
def my_drills(db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER))):
    player = player_service.get_player_by_user_id(db, user.id)
    return db.query(PlayerDrill).filter(PlayerDrill.player_id == player.id).order_by(PlayerDrill.assigned_at.desc()).all()
