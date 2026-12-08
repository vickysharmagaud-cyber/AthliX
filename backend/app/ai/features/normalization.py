"""
Feature normalization (section 27). Nothing downstream should ever consume
raw pixel coordinates — everything is scaled relative to torso/shoulder/hip
size so results are less dependent on camera distance.
"""
import numpy as np

from app.ai.pose.detector import PoseFrame

FEATURE_SCHEMA_VERSION = "1.0"


def _xy(frame: PoseFrame, name: str):
    lm = frame.as_dict(name)
    if lm is None or lm.visibility < 0.3:
        return None
    return np.array([lm.x, lm.y])


def torso_scale(frame: PoseFrame) -> float | None:
    """Distance from shoulder-center to hip-center; the primary scale reference."""
    ls, rs = _xy(frame, "LEFT_SHOULDER"), _xy(frame, "RIGHT_SHOULDER")
    lh, rh = _xy(frame, "LEFT_HIP"), _xy(frame, "RIGHT_HIP")
    if any(p is None for p in [ls, rs, lh, rh]):
        return None
    shoulder_mid = (ls + rs) / 2
    hip_mid = (lh + rh) / 2
    d = float(np.linalg.norm(shoulder_mid - hip_mid))
    return d if d > 1e-6 else None


def shoulder_width(frame: PoseFrame) -> float | None:
    ls, rs = _xy(frame, "LEFT_SHOULDER"), _xy(frame, "RIGHT_SHOULDER")
    if ls is None or rs is None:
        return None
    return float(np.linalg.norm(ls - rs)) or None


def hip_width(frame: PoseFrame) -> float | None:
    lh, rh = _xy(frame, "LEFT_HIP"), _xy(frame, "RIGHT_HIP")
    if lh is None or rh is None:
        return None
    return float(np.linalg.norm(lh - rh)) or None
