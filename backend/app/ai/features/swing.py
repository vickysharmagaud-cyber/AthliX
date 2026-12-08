"""
Bat swing features (section 24). These are BODY-MOTION PROXIES only — no bat
is detected/tracked in v1, so we never claim exact bat speed.
"""
from typing import List

import numpy as np

from app.ai.pose.detector import PoseFrame
from app.ai.features.normalization import torso_scale
from app.ai.features.angles import frame_elbow_angles


def _xy(frame: PoseFrame, name: str):
    lm = frame.as_dict(name)
    if lm is None or lm.visibility < 0.3:
        return None
    return np.array([lm.x, lm.y])


def extract_swing_features(sequence: List[PoseFrame], fps: float) -> dict:
    elbow_angle_changes, wrist_speeds, shoulder_rotation_proxy, hand_disp = [], [], [], []

    prev_lw, prev_rw = None, None
    prev_elbow_avg = None
    for frame in sequence:
        scale = torso_scale(frame) or 1.0
        lw, rw = _xy(frame, "LEFT_WRIST"), _xy(frame, "RIGHT_WRIST")
        ls, rs = _xy(frame, "LEFT_SHOULDER"), _xy(frame, "RIGHT_SHOULDER")

        le, re = frame_elbow_angles(frame)
        if le is not None and re is not None:
            avg_elbow = (le + re) / 2
            if prev_elbow_avg is not None:
                elbow_angle_changes.append(abs(avg_elbow - prev_elbow_avg))
            prev_elbow_avg = avg_elbow

        if prev_rw is not None and rw is not None:
            wrist_speeds.append(float(np.linalg.norm(rw - prev_rw) * fps / scale))
        if prev_lw is not None and lw is not None:
            hand_disp.append(float(np.linalg.norm(lw - prev_lw) / scale))

        if ls is not None and rs is not None:
            shoulder_rotation_proxy.append(float(np.linalg.norm(ls - rs) / scale))

        prev_lw, prev_rw = lw, rw

    def agg(values, name):
        arr = np.array(values) if values else np.array([0.0])
        return {f"{name}_mean": float(np.mean(arr)), f"{name}_max": float(np.max(arr)), f"{name}_std": float(np.std(arr))}

    features = {}
    features.update(agg(elbow_angle_changes, "elbow_angle_change"))
    features.update(agg(wrist_speeds, "wrist_speed"))
    features.update(agg(shoulder_rotation_proxy, "shoulder_rotation_proxy"))
    features.update(agg(hand_disp, "hand_displacement"))
    features["swing_duration"] = float(len(sequence) / fps) if fps else 0.0
    features["peak_angular_velocity"] = float(np.max(elbow_angle_changes) * fps) if elbow_angle_changes else 0.0
    return features
