"""
Temporal features + v1 movement-based shot segmentation (sections 19, 26).
A dedicated temporal action detector can replace `segment_active_window` later
without changing anything downstream (feature_pipeline just calls this module).
"""
from typing import List

import numpy as np

from app.ai.pose.detector import PoseFrame
from app.ai.features.normalization import torso_scale


def _wrist_speed_series(sequence: List[PoseFrame], fps: float) -> np.ndarray:
    speeds = [0.0]
    prev = None
    for frame in sequence:
        lm = frame.as_dict("RIGHT_WRIST")
        scale = torso_scale(frame) or 1.0
        if lm is None or lm.visibility < 0.3:
            speeds.append(speeds[-1])
            continue
        pos = np.array([lm.x, lm.y])
        if prev is not None:
            speeds.append(float(np.linalg.norm(pos - prev) * fps / scale))
        prev = pos
    return np.array(speeds)


def segment_active_window(sequence: List[PoseFrame], fps: float) -> List[PoseFrame]:
    """Isolate the active shot interval using a simple movement-energy heuristic:
    keep frames from the first sustained speed rise to the last, padded slightly."""
    if len(sequence) < 5:
        return sequence
    speeds = _wrist_speed_series(sequence, fps)
    if speeds.max() <= 1e-6:
        return sequence
    threshold = speeds.mean() + 0.5 * speeds.std()
    active_idx = np.where(speeds >= threshold)[0]
    if len(active_idx) == 0:
        return sequence
    start = max(0, active_idx[0] - 2)
    end = min(len(sequence), active_idx[-1] + 3)
    return sequence[start:end]


def extract_temporal_features(full_sequence: List[PoseFrame], active_sequence: List[PoseFrame], fps: float) -> dict:
    total_duration = len(full_sequence) / fps if fps else 0.0
    active_duration = len(active_sequence) / fps if fps else 0.0

    speeds = _wrist_speed_series(active_sequence, fps) if active_sequence else np.array([0.0])
    peak_idx = int(np.argmax(speeds)) if len(speeds) else 0
    backswing_duration = peak_idx / fps if fps else 0.0
    forward_swing_duration = max(0.0, active_duration - backswing_duration)

    return {
        "movement_duration": float(total_duration),
        "active_shot_duration": float(active_duration),
        "backswing_duration": float(backswing_duration),
        "forward_swing_duration": float(forward_swing_duration),
        "follow_through_duration": float(max(0.0, active_duration - backswing_duration - forward_swing_duration * 0.5)),
        "peak_speed_relative_time": float(peak_idx / len(speeds)) if len(speeds) else 0.0,
    }
