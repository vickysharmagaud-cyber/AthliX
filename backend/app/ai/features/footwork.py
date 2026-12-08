"""
Footwork features (section 22). These are pose-derived MOVEMENT PROXIES,
not ground-truth force/weight measurements — pose estimation alone cannot
measure force (explicitly called out in the spec).
"""
from typing import List

import numpy as np

from app.ai.pose.detector import PoseFrame
from app.ai.features.normalization import torso_scale


def _xy(frame: PoseFrame, name: str):
    lm = frame.as_dict(name)
    if lm is None or lm.visibility < 0.3:
        return None
    return np.array([lm.x, lm.y])


def extract_footwork_features(sequence: List[PoseFrame], fps: float) -> dict:
    front_foot_disp, back_foot_disp, stride_lengths, stance_widths = [], [], [], []
    first_move_time = None

    prev_lf, prev_rf = None, None
    for i, frame in enumerate(sequence):
        scale = torso_scale(frame) or 1.0
        lf, rf = _xy(frame, "LEFT_FOOT_INDEX"), _xy(frame, "RIGHT_FOOT_INDEX")
        la, ra = _xy(frame, "LEFT_ANKLE"), _xy(frame, "RIGHT_ANKLE")

        if lf is not None and rf is not None:
            stance_widths.append(float(np.linalg.norm(lf - rf) / scale))
            stride_lengths.append(float(abs(lf[1] - rf[1]) / scale))

        if prev_lf is not None and lf is not None:
            d = float(np.linalg.norm(lf - prev_lf) / scale)
            front_foot_disp.append(d)
            if first_move_time is None and d > 0.02:
                first_move_time = i / fps if fps else 0.0
        if prev_rf is not None and rf is not None:
            back_foot_disp.append(float(np.linalg.norm(rf - prev_rf) / scale))

        if lf is not None:
            prev_lf = lf
        if rf is not None:
            prev_rf = rf

    def agg(values, name):
        arr = np.array(values) if values else np.array([0.0])
        return {
            f"{name}_mean": float(np.mean(arr)),
            f"{name}_max": float(np.max(arr)),
            f"{name}_std": float(np.std(arr)),
        }

    features = {}
    features.update(agg(front_foot_disp, "front_foot_displacement"))
    features.update(agg(back_foot_disp, "back_foot_displacement"))
    features.update(agg(stride_lengths, "stride_length"))
    features.update(agg(stance_widths, "stance_width"))
    features["initial_movement_time"] = float(first_move_time) if first_move_time is not None else 0.0
    return features
