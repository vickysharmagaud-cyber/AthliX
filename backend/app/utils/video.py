"""
Video readability/metadata inspection via OpenCV (section 11).
Kept separate from the pose pipeline so upload-time validation stays cheap.
"""
from dataclasses import dataclass

import cv2


@dataclass
class VideoInfo:
    readable: bool
    duration_seconds: float
    fps: float
    frame_count: int
    width: int
    height: int
    error: str | None = None


def inspect_video(path: str) -> VideoInfo:
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return VideoInfo(False, 0, 0, 0, 0, 0, error="File could not be opened as a video.")

    fps = cap.get(cv2.CAP_PROP_FPS) or 0
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)

    # Confirm at least the first frame actually decodes.
    ok, _ = cap.read()
    cap.release()

    if not ok:
        return VideoInfo(False, 0, fps, frame_count, width, height, error="Video has no readable frames.")
    if fps <= 0 or frame_count <= 0:
        return VideoInfo(False, 0, fps, frame_count, width, height, error="Video is missing FPS/frame metadata.")

    duration = frame_count / fps
    return VideoInfo(True, duration, fps, frame_count, width, height)
