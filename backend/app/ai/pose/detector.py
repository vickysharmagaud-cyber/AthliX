"""
MediaPipe Pose Landmarker wrapper (sections 14-16).
Uses the modern MediaPipe Tasks API (PoseLandmarker) with the `full` model by
default; `heavy` can be selected via POSE_MODEL for higher-quality offline runs.

Model files (.task) are NOT bundled in this repo (binary assets). Download them
once via download_pose_models.sh (see ml/configs) into backend/app/ai/pose/weights/.
"""
import os
from dataclasses import dataclass, field
from typing import List

import numpy as np

from app.core.config import settings
from app.core.logging import logger

IMPORTANT_LANDMARKS = {
    "NOSE": 0,
    "LEFT_SHOULDER": 11,
    "RIGHT_SHOULDER": 12,
    "LEFT_ELBOW": 13,
    "RIGHT_ELBOW": 14,
    "LEFT_WRIST": 15,
    "RIGHT_WRIST": 16,
    "LEFT_HIP": 23,
    "RIGHT_HIP": 24,
    "LEFT_KNEE": 25,
    "RIGHT_KNEE": 26,
    "LEFT_ANKLE": 27,
    "RIGHT_ANKLE": 28,
    "LEFT_HEEL": 29,
    "RIGHT_HEEL": 30,
    "LEFT_FOOT_INDEX": 31,
    "RIGHT_FOOT_INDEX": 32,
}

WEIGHTS_DIR = os.path.join(os.path.dirname(__file__), "weights")
MODEL_FILES = {
    "full": os.path.join(WEIGHTS_DIR, "pose_landmarker_full.task"),
    "heavy": os.path.join(WEIGHTS_DIR, "pose_landmarker_heavy.task"),
}


@dataclass
class LandmarkPoint:
    name: str
    x: float
    y: float
    z: float
    visibility: float
    presence: float


@dataclass
class PoseFrame:
    frame_index: int
    timestamp_ms: float
    visibility_score: float
    landmarks: List[LandmarkPoint] = field(default_factory=list)

    def as_dict(self, name: str) -> LandmarkPoint | None:
        for lm in self.landmarks:
            if lm.name == name:
                return lm
        return None


class PoseDetectorUnavailable(Exception):
    """Raised when the requested .task model file is missing."""


class PoseDetector:
    """Thin, resource-safe wrapper around mediapipe.tasks PoseLandmarker."""

    def __init__(self, model_variant: str | None = None):
        self.model_variant = model_variant or settings.POSE_MODEL
        self._landmarker = None

    def _ensure_loaded(self):
        if self._landmarker is not None:
            return
        model_path = MODEL_FILES.get(self.model_variant)
        if not model_path or not os.path.exists(model_path):
            raise PoseDetectorUnavailable(
                f"Pose model '{self.model_variant}' not found at {model_path}. "
                f"Run scripts/download_pose_models.sh first."
            )
        import mediapipe as mp
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision as mp_vision

        base_options = mp_python.BaseOptions(model_asset_path=model_path)
        options = mp_vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=mp_vision.RunningMode.VIDEO,
            num_poses=settings.POSE_NUM_POSES,
            min_pose_detection_confidence=settings.POSE_MIN_DETECTION_CONFIDENCE,
            min_pose_presence_confidence=settings.POSE_MIN_PRESENCE_CONFIDENCE,
            min_tracking_confidence=settings.POSE_MIN_TRACKING_CONFIDENCE,
        )
        self._mp = mp
        self._landmarker = mp_vision.PoseLandmarker.create_from_options(options)
        logger.info(f"Loaded MediaPipe Pose Landmarker ({self.model_variant})")

    def detect(self, rgb_frame: np.ndarray, frame_index: int, timestamp_ms: int) -> PoseFrame | None:
        """rgb_frame must already be RGB (see processor.py which does BGR->RGB)."""
        self._ensure_loaded()
        mp_image = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=rgb_frame)
        result = self._landmarker.detect_for_video(mp_image, timestamp_ms)

        if not result.pose_landmarks:
            return None

        pose = result.pose_landmarks[0]  # single primary athlete (section 14)
        points: List[LandmarkPoint] = []
        for name, idx in IMPORTANT_LANDMARKS.items():
            lm = pose[idx]
            points.append(LandmarkPoint(
                name=name, x=lm.x, y=lm.y, z=lm.z,
                visibility=getattr(lm, "visibility", 0.0),
                presence=getattr(lm, "presence", 0.0),
            ))

        vis_score = float(np.mean([p.visibility for p in points])) if points else 0.0
        return PoseFrame(frame_index=frame_index, timestamp_ms=timestamp_ms, visibility_score=vis_score, landmarks=points)

    def close(self):
        if self._landmarker is not None:
            self._landmarker.close()
            self._landmarker = None
