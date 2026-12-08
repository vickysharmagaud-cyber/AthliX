from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.exceptions import NotFoundError, ForbiddenError
from app.api.deps import require_roles
from app.models.user import User, UserRole
from app.models.video import Video, VideoStatus
from app.schemas.video import VideoOut, UploadResponse
from app.services import player_service, video_service, analysis_service

router = APIRouter(prefix="/videos", tags=["videos"])


@router.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.PLAYER)),
):
    player = player_service.get_player_by_user_id(db, user.id)

    raw = await file.read()
    size_bytes = len(raw)
    file.file.seek(0)
    import io
    file.file = io.BytesIO(raw)

    video, job = video_service.save_and_register_video(db, player.id, file, size_bytes)

    # Async at the application level (section 12). BackgroundTasks for the MVP;
    # analysis_service.start_analysis_job is decoupled so it can move to a real
    # worker (Celery/Redis) later without changing this call site.
    background_tasks.add_task(analysis_service.start_analysis_job, video.id)

    return UploadResponse(video_id=video.id, analysis_job_id=job.id, status=job.status.value)


@router.get("", response_model=list[VideoOut])
def list_my_videos(db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER))):
    player = player_service.get_player_by_user_id(db, user.id)
    videos = db.query(Video).filter(Video.player_id == player.id).order_by(Video.uploaded_at.desc()).all()
    return videos


@router.get("/{video_id}", response_model=VideoOut)
def get_video(video_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER))):
    video = video_service.get_video_or_404(db, video_id)
    player = player_service.get_player_by_user_id(db, user.id)
    if video.player_id != player.id:
        raise ForbiddenError("You do not have access to this video.")
    return video


@router.delete("/{video_id}", status_code=204)
def delete_video(video_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.PLAYER))):
    video = video_service.get_video_or_404(db, video_id)
    player = player_service.get_player_by_user_id(db, user.id)
    if video.player_id != player.id:
        raise ForbiddenError("You do not have access to this video.")
    video.status = VideoStatus.DELETED
    db.commit()
