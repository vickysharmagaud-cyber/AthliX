from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import desc, and_

from app.core.exceptions import NotFoundError, ValidationError
from app.models.player import Player
from app.models.user import User
from app.models.video import Video
from app.models.analysis import Analysis
from app.models.scout import Scout
from app.models.shortlist import Shortlist, Priority


def search_player_pool(
    db: Session,
    scout_id: int,
    name: Optional[str] = None,
    city: Optional[str] = None,
    role: Optional[str] = None,
    min_score: Optional[float] = None,
    max_score: Optional[float] = None,
    shot_type: Optional[str] = None,
) -> list[dict]:
    """Latest analysis per player, joined for a data-view (section 9 — no ranking
    is asserted here; the frontend renders this as a sortable table)."""
    query = db.query(Player, User).join(User, Player.user_id == User.id)
    if name:
        query = query.filter(User.name.ilike(f"%{name}%"))
    if city:
        query = query.filter(Player.city.ilike(f"%{city}%"))
    if role:
        query = query.filter(Player.primary_role == role)

    players = query.all()
    shortlisted_ids = {
        s.player_id for s in db.query(Shortlist).filter(Shortlist.scout_id == scout_id).all()
    }

    results = []
    for player, user in players:
        latest = (
            db.query(Analysis)
            .join(Video, Analysis.video_id == Video.id)
            .filter(Video.player_id == player.id)
            .order_by(desc(Analysis.created_at))
            .first()
        )
        overall = latest.overall_score if latest else None
        if min_score is not None and (overall is None or overall < min_score):
            continue
        if max_score is not None and (overall is None or overall > max_score):
            continue
        if shot_type and (not latest or latest.predicted_shot != shot_type):
            continue

        results.append({
            "player_id": player.id,
            "name": user.name,
            "age": player.age,
            "city": player.city,
            "primary_role": player.primary_role,
            "overall_score": overall,
            "batting_score": latest.bat_swing_score if latest else None,
            "footwork_score": latest.footwork_score if latest else None,
            "balance_score": latest.balance_score if latest else None,
            "latest_shot": latest.predicted_shot if latest else None,
            "last_analysis_at": latest.created_at.isoformat() if latest else None,
            "is_shortlisted": player.id in shortlisted_ids,
        })
    return results


def get_scout_by_user_id(db: Session, user_id: int) -> Scout:
    scout = db.query(Scout).filter(Scout.user_id == user_id).first()
    if not scout:
        raise NotFoundError("Scout profile not found.")
    return scout


def add_to_shortlist(db: Session, scout_id: int, player_id: int, priority: str, notes: Optional[str]) -> Shortlist:
    if not db.get(Player, player_id):
        raise NotFoundError("Player not found.")
    existing = db.query(Shortlist).filter(Shortlist.scout_id == scout_id, Shortlist.player_id == player_id).first()
    if existing:
        raise ValidationError("Player is already on your shortlist.", code="ALREADY_SHORTLISTED")

    entry = Shortlist(scout_id=scout_id, player_id=player_id, priority=Priority(priority), notes=notes)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def update_shortlist(db: Session, scout_id: int, shortlist_id: int, priority: Optional[str], notes: Optional[str]) -> Shortlist:
    entry = db.get(Shortlist, shortlist_id)
    if not entry or entry.scout_id != scout_id:
        raise NotFoundError("Shortlist entry not found.")
    if priority:
        entry.priority = Priority(priority)
    if notes is not None:
        entry.notes = notes
    db.commit()
    db.refresh(entry)
    return entry


def remove_from_shortlist(db: Session, scout_id: int, shortlist_id: int) -> None:
    entry = db.get(Shortlist, shortlist_id)
    if not entry or entry.scout_id != scout_id:
        raise NotFoundError("Shortlist entry not found.")
    db.delete(entry)
    db.commit()


def get_shortlist(db: Session, scout_id: int) -> list[dict]:
    entries = db.query(Shortlist).filter(Shortlist.scout_id == scout_id).order_by(desc(Shortlist.created_at)).all()
    out = []
    for e in entries:
        player = db.get(Player, e.player_id)
        user = db.get(User, player.user_id) if player else None
        out.append({
            "id": e.id, "player_id": e.player_id, "player_name": user.name if user else "Unknown",
            "priority": e.priority.value, "notes": e.notes, "created_at": e.created_at.isoformat(),
        })
    return out
