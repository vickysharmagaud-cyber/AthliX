from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.session import get_db
from app.core.exceptions import NotFoundError
from app.api.deps import require_roles
from app.models.user import User, UserRole
from app.models.analysis import AnalysisJob, Analysis, JobStatus
from app.models.model_version import ModelVersion
from app.models.video import Video

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
def list_users(db: Session = Depends(get_db), _user: User = Depends(require_roles(UserRole.ADMIN))):
    users = db.query(User).all()
    return [
        {"id": u.id, "name": u.name, "email": u.email, "role": u.role.value, "is_active": u.is_active}
        for u in users
    ]


@router.put("/users/{user_id}/disable")
def disable_user(user_id: int, db: Session = Depends(get_db), _user: User = Depends(require_roles(UserRole.ADMIN))):
    target = db.get(User, user_id)
    if not target:
        raise NotFoundError("User not found.")
    target.is_active = False
    db.commit()
    return {"success": True}


@router.get("/jobs")
def list_jobs(db: Session = Depends(get_db), _user: User = Depends(require_roles(UserRole.ADMIN))):
    jobs = db.query(AnalysisJob).order_by(AnalysisJob.id.desc()).limit(100).all()
    return [
        {"id": j.id, "video_id": j.video_id, "status": j.status.value, "current_stage": j.current_stage.value,
         "progress": j.progress, "error_message": j.error_message}
        for j in jobs
    ]


@router.get("/jobs/failed")
def list_failed_jobs(db: Session = Depends(get_db), _user: User = Depends(require_roles(UserRole.ADMIN))):
    jobs = db.query(AnalysisJob).filter(AnalysisJob.status == JobStatus.FAILED).order_by(AnalysisJob.id.desc()).all()
    return [{"id": j.id, "video_id": j.video_id, "error_message": j.error_message} for j in jobs]


@router.get("/models")
def list_models(db: Session = Depends(get_db), _user: User = Depends(require_roles(UserRole.ADMIN))):
    versions = db.query(ModelVersion).order_by(ModelVersion.model_name, ModelVersion.version.desc()).all()
    return [
        {"id": m.id, "model_name": m.model_name, "version": m.version, "is_active": m.is_active,
         "is_demo": m.is_demo, "feature_schema_version": m.feature_schema_version, "metrics": m.metrics_json}
        for m in versions
    ]


@router.post("/models/activate")
def activate_model(model_version_id: int, db: Session = Depends(get_db), _user: User = Depends(require_roles(UserRole.ADMIN))):
    target = db.get(ModelVersion, model_version_id)
    if not target:
        raise NotFoundError("Model version not found.")
    db.query(ModelVersion).filter(ModelVersion.model_name == target.model_name).update({"is_active": False})
    target.is_active = True
    db.commit()
    return {"success": True, "note": "Restart the API process for ModelManager to pick up the new active version."}


@router.get("/statistics")
def statistics(db: Session = Depends(get_db), _user: User = Depends(require_roles(UserRole.ADMIN))):
    return {
        "total_users": db.query(func.count(User.id)).scalar(),
        "total_players": db.query(func.count(User.id)).filter(User.role == UserRole.PLAYER).scalar(),
        "total_scouts": db.query(func.count(User.id)).filter(User.role == UserRole.SCOUT).scalar(),
        "total_videos": db.query(func.count(Video.id)).scalar(),
        "total_analyses": db.query(func.count(Analysis.id)).scalar(),
        "jobs_queued": db.query(func.count(AnalysisJob.id)).filter(AnalysisJob.status == JobStatus.QUEUED).scalar(),
        "jobs_processing": db.query(func.count(AnalysisJob.id)).filter(AnalysisJob.status == JobStatus.PROCESSING).scalar(),
        "jobs_failed": db.query(func.count(AnalysisJob.id)).filter(AnalysisJob.status == JobStatus.FAILED).scalar(),
    }
