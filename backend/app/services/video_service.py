import os
from datetime import datetime, timezone

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import VideoError, NotFoundError
from app.models.video import Video, VideoStatus
from app.models.analysis import AnalysisJob, JobStatus, JobStage
from app.storage.local import LocalStorage
from app.utils.files import sanitize_filename, generate_storage_key
from app.utils.video import inspect_video

storage = LocalStorage(base_dir=settings.UPLOAD_DIR)


def validate_upload(file: UploadFile, size_bytes: int) -> None:
    if file.content_type not in settings.allowed_video_types_list:
        raise VideoError(
            f"Unsupported file type '{file.content_type}'. Allowed: {', '.join(settings.allowed_video_types_list)}",
            code="VIDEO_INVALID",
        )
    max_bytes = settings.MAX_VIDEO_SIZE_MB * 1024 * 1024
    if size_bytes > max_bytes:
        raise VideoError(f"File exceeds the {settings.MAX_VIDEO_SIZE_MB}MB limit.", code="VIDEO_TOO_LARGE")


def save_and_register_video(db: Session, player_id: int, file: UploadFile, size_bytes: int) -> tuple[Video, AnalysisJob]:
    validate_upload(file, size_bytes)

    clean_name = sanitize_filename(file.filename or "upload.mp4")
    storage_key = generate_storage_key(player_id, clean_name, subdir="original")

    file.file.seek(0)
    storage.save(storage_key, file.file)
    full_path = storage.get_path(storage_key)

    info = inspect_video(full_path)
    if not info.readable:
        storage.delete(storage_key)
        raise VideoError(info.error or "Unable to read the uploaded video.", code="INVALID_VIDEO")

    if info.duration_seconds > settings.MAX_VIDEO_DURATION_SECONDS:
        storage.delete(storage_key)
        raise VideoError(
            f"Video exceeds the {settings.MAX_VIDEO_DURATION_SECONDS}s duration limit.",
            code="VIDEO_TOO_LONG",
        )

    video = Video(
        player_id=player_id,
        original_filename=clean_name,
        storage_key=storage_key,
        mime_type=file.content_type,
        file_size=size_bytes,
        duration_seconds=info.duration_seconds,
        fps=info.fps,
        frame_count=info.frame_count,
        width=info.width,
        height=info.height,
        status=VideoStatus.READY,
        uploaded_at=datetime.now(timezone.utc),
    )
    db.add(video)
    db.flush()

    job = AnalysisJob(
        video_id=video.id,
        status=JobStatus.QUEUED,
        current_stage=JobStage.UPLOADED,
        progress=0,
    )
    db.add(job)
    db.commit()
    db.refresh(video)
    db.refresh(job)
    return video, job


def get_video_path(video: Video) -> str:
    return storage.get_path(video.storage_key)


def get_video_or_404(db: Session, video_id: int) -> Video:
    video = db.get(Video, video_id)
    if not video or video.status == VideoStatus.DELETED:
        raise NotFoundError("Video not found.")
    return video
