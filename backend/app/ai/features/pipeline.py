"""
Combines all feature groups into one ordered, versioned feature vector
(sections 20, 27, 84). FEATURE_ORDER is the single source of truth for what
a model expects — ModelManager compares this against each model's stored
`feature_list` metadata before predicting.
"""
from typing import List

from app.ai.pose.detector import PoseFrame
from app.ai.features.normalization import FEATURE_SCHEMA_VERSION
from app.ai.features.angles import frame_elbow_angles, frame_knee_angles, frame_hip_angles, frame_shoulder_angle, frame_trunk_lean, series_stats
from app.ai.features.footwork import extract_footwork_features
from app.ai.features.balance import extract_balance_features
from app.ai.features.swing import extract_swing_features
from app.ai.features.timing import segment_active_window, extract_temporal_features


def _angle_series_features(sequence: List[PoseFrame], fps: float) -> dict:
    left_elbow, right_elbow, left_knee, right_knee, left_hip, right_hip, shoulder, trunk = ([] for _ in range(8))
    for frame in sequence:
        le, re = frame_elbow_angles(frame)
        lk, rk = frame_knee_angles(frame)
        lh, rh = frame_hip_angles(frame)
        left_elbow.append(le); right_elbow.append(re)
        left_knee.append(lk); right_knee.append(rk)
        left_hip.append(lh); right_hip.append(rh)
        shoulder.append(frame_shoulder_angle(frame))
        trunk.append(frame_trunk_lean(frame))

    features = {}
    for name, series in [
        ("left_elbow_angle", left_elbow), ("right_elbow_angle", right_elbow),
        ("left_knee_angle", left_knee), ("right_knee_angle", right_knee),
        ("left_hip_angle", left_hip), ("right_hip_angle", right_hip),
        ("shoulder_angle", shoulder), ("trunk_lean_angle", trunk),
    ]:
        stats = series_stats(series, fps)
        for stat_name, value in stats.items():
            features[f"{name}_{stat_name}"] = value
    return features


def build_feature_vector(full_sequence: List[PoseFrame], fps: float) -> dict:
    """Returns {feature_name: value} for the full, ordered feature set (schema v1.0)."""
    active_sequence = segment_active_window(full_sequence, fps)

    features = {}
    features.update(_angle_series_features(active_sequence, fps))
    features.update(extract_footwork_features(active_sequence, fps))
    features.update(extract_balance_features(active_sequence))
    features.update(extract_swing_features(active_sequence, fps))
    features.update(extract_temporal_features(full_sequence, active_sequence, fps))
    return features


def ordered_vector(features: dict, feature_list: List[str]) -> List[float]:
    """Projects a feature dict onto a model's expected ordered feature_list.
    Raises KeyError if the pipeline's current output does not cover a feature
    the model needs — caller should translate this into MODEL_FEATURE_SCHEMA_MISMATCH."""
    return [float(features[name]) for name in feature_list]


FEATURE_SCHEMA_VERSION_CURRENT = FEATURE_SCHEMA_VERSION
