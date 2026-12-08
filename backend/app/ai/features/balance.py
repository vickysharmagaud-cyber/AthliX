"""Balance features (section 23) — head/knee/hip/shoulder stability, normalized."""
from typing import List

import numpy as np

from app.ai.pose.detector import PoseFrame
from app.ai.features.normalization import torso_scale
from app.ai.features.angles import frame_trunk_lean, frame_knee_angles


def _xy(frame: PoseFrame, name: str):
    lm = frame.as_dict(name)
    if lm is None or lm.visibility < 0.3:
        return None
    return np.array([lm.x, lm.y])


def extract_balance_features(sequence: List[PoseFrame]) -> dict:
    head_disp, knee_symmetry, hip_align, shoulder_align, trunk_leans, ankle_stability = [], [], [], [], [], []

    prev_nose = None
    for frame in sequence:
        scale = torso_scale(frame) or 1.0
        nose = _xy(frame, "NOSE")
        ls, rs = _xy(frame, "LEFT_SHOULDER"), _xy(frame, "RIGHT_SHOULDER")
        lh, rh = _xy(frame, "LEFT_HIP"), _xy(frame, "RIGHT_HIP")
        la, ra = _xy(frame, "LEFT_ANKLE"), _xy(frame, "RIGHT_ANKLE")

        if nose is not None and ls is not None and rs is not None:
            shoulder_mid = (ls + rs) / 2
            head_disp.append(float(np.linalg.norm(nose - shoulder_mid) / scale))
            shoulder_align.append(float(abs(ls[1] - rs[1]) / scale))

        if lh is not None and rh is not None:
            hip_align.append(float(abs(lh[1] - rh[1]) / scale))

        lk, rk = frame_knee_angles(frame)
        if lk is not None and rk is not None:
            knee_symmetry.append(float(abs(lk - rk)))

        lean = frame_trunk_lean(frame)
        if lean is not None:
            trunk_leans.append(lean)

        if la is not None and ra is not None:
            ankle_stability.append(float(np.linalg.norm(la - ra) / scale))

        if prev_nose is not None and nose is not None:
            pass  # reserved for velocity-of-head if needed later
        prev_nose = nose

    def agg(values, name):
        arr = np.array(values) if values else np.array([0.0])
        return {f"{name}_mean": float(np.mean(arr)), f"{name}_std": float(np.std(arr)), f"{name}_max": float(np.max(arr))}

    features = {}
    features.update(agg(head_disp, "head_displacement"))
    features.update(agg(knee_symmetry, "knee_symmetry_diff"))
    features.update(agg(hip_align, "hip_alignment"))
    features.update(agg(shoulder_align, "shoulder_alignment"))
    features.update(agg(trunk_leans, "trunk_lean"))
    features.update(agg(ankle_stability, "ankle_stability"))
    return features
