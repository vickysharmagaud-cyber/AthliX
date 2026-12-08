"""
Angle feature extraction (section 21). Pure geometry — no DB, no ML imports
(section 102: AI modules stay independent from database modules).
"""
from typing import List, Optional

import numpy as np

from app.ai.pose.detector import PoseFrame

Point = tuple[float, float]


def calculate_angle(a: Point, b: Point, c: Point) -> float:
    """Angle at vertex b (degrees), given three 2D points."""
    a, b, c = np.array(a), np.array(b), np.array(c)
    ba = a - b
    bc = c - b
    denom = (np.linalg.norm(ba) * np.linalg.norm(bc))
    if denom == 0:
        return 0.0
    cosine = np.clip(np.dot(ba, bc) / denom, -1.0, 1.0)
    return float(np.degrees(np.arccos(cosine)))


def _xy(frame: PoseFrame, name: str) -> Optional[Point]:
    lm = frame.as_dict(name)
    if lm is None or lm.visibility < 0.3:
        return None
    return (lm.x, lm.y)


def frame_elbow_angles(frame: PoseFrame) -> tuple[Optional[float], Optional[float]]:
    left = _points_or_none(frame, "LEFT_SHOULDER", "LEFT_ELBOW", "LEFT_WRIST")
    right = _points_or_none(frame, "RIGHT_SHOULDER", "RIGHT_ELBOW", "RIGHT_WRIST")
    return (
        calculate_angle(*left) if left else None,
        calculate_angle(*right) if right else None,
    )


def frame_knee_angles(frame: PoseFrame) -> tuple[Optional[float], Optional[float]]:
    left = _points_or_none(frame, "LEFT_HIP", "LEFT_KNEE", "LEFT_ANKLE")
    right = _points_or_none(frame, "RIGHT_HIP", "RIGHT_KNEE", "RIGHT_ANKLE")
    return (
        calculate_angle(*left) if left else None,
        calculate_angle(*right) if right else None,
    )


def frame_hip_angles(frame: PoseFrame) -> tuple[Optional[float], Optional[float]]:
    left = _points_or_none(frame, "LEFT_SHOULDER", "LEFT_HIP", "LEFT_KNEE")
    right = _points_or_none(frame, "RIGHT_SHOULDER", "RIGHT_HIP", "RIGHT_KNEE")
    return (
        calculate_angle(*left) if left else None,
        calculate_angle(*right) if right else None,
    )


def frame_shoulder_angle(frame: PoseFrame) -> Optional[float]:
    pts = _points_or_none(frame, "LEFT_SHOULDER", "RIGHT_SHOULDER", "RIGHT_HIP")
    return calculate_angle(*pts) if pts else None


def frame_trunk_lean(frame: PoseFrame) -> Optional[float]:
    ls, rs = _xy(frame, "LEFT_SHOULDER"), _xy(frame, "RIGHT_SHOULDER")
    lh, rh = _xy(frame, "LEFT_HIP"), _xy(frame, "RIGHT_HIP")
    if not all([ls, rs, lh, rh]):
        return None
    shoulder_mid = ((ls[0] + rs[0]) / 2, (ls[1] + rs[1]) / 2)
    hip_mid = ((lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2)
    vertical_ref = (hip_mid[0], hip_mid[1] - 1.0)
    return calculate_angle(shoulder_mid, hip_mid, vertical_ref)


def _points_or_none(frame: PoseFrame, *names: str) -> Optional[tuple[Point, Point, Point]]:
    pts = [_xy(frame, n) for n in names]
    if any(p is None for p in pts):
        return None
    return tuple(pts)  # type: ignore


def series_stats(values: List[Optional[float]], fps: float) -> dict:
    """mean/min/max/std/range/peak/time-of-peak/velocity/acceleration for one signal (section 21)."""
    clean = [v for v in values if v is not None]
    if len(clean) < 2:
        return {"mean": 0.0, "min": 0.0, "max": 0.0, "std": 0.0, "range": 0.0,
                "peak": 0.0, "time_of_peak": 0.0, "velocity": 0.0, "acceleration": 0.0}

    arr = np.array(clean, dtype=float)
    peak_idx = int(np.argmax(np.abs(arr - arr.mean())))
    velocity = np.gradient(arr) * fps
    acceleration = np.gradient(velocity) * fps if len(velocity) > 2 else np.zeros_like(velocity)

    return {
        "mean": float(np.mean(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
        "std": float(np.std(arr)),
        "range": float(np.max(arr) - np.min(arr)),
        "peak": float(arr[peak_idx]),
        "time_of_peak": float(peak_idx / fps) if fps else 0.0,
        "velocity": float(np.mean(np.abs(velocity))),
        "acceleration": float(np.mean(np.abs(acceleration))),
    }
