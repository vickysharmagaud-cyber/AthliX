"""
Frame sampling + pose-sequence extraction (sections 14-17).
Releases OpenCV/MediaPipe resources deterministically (section 89).
"""
from typing import List

import cv2

from app.core.config import settings
from app.core.logging import logger
from app.ai.pose.detector import PoseDetector, PoseFrame


def extract_pose_sequence(video_path: str, model_variant: str | None = None) -> List[PoseFrame]:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video for pose extraction: {video_path}")

    original_fps = cap.get(cv2.CAP_PROP_FPS) or settings.TARGET_FPS
    sample_interval = max(1, round(original_fps / settings.TARGET_FPS))

    detector = PoseDetector(model_variant=model_variant)
    sequence: List[PoseFrame] = []

    frame_idx = 0
    try:
        while True:
            ok, frame_bgr = cap.read()
            if not ok:
                break
            if frame_idx % sample_interval == 0:
                rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
                timestamp_ms = int((frame_idx / original_fps) * 1000)
                pose_frame = detector.detect(rgb, frame_idx, timestamp_ms)
                if pose_frame is not None:
                    sequence.append(pose_frame)
            frame_idx += 1
    finally:
        cap.release()
        detector.close()

    logger.info(f"Extracted {len(sequence)} pose frames from {frame_idx} raw frames ({video_path})")
    return sequence
