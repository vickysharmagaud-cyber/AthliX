"""
Pose quality control (section 18). Decides whether a video has enough
reliable pose data to justify a real performance assessment.
"""
from dataclasses import dataclass
from typing import List

import numpy as np

from app.core.config import settings
from app.ai.pose.detector import PoseFrame

REQUIRED_VISIBILITY_THRESHOLD = 0.5


@dataclass
class QualityReport:
    pose_quality_score: float
    valid_frame_ratio: float
    total_frames_seen: int
    valid_frames: int
    sufficient: bool
    reliability: str  # HIGH | MEDIUM | LOW
    reason: str | None = None


def assess_quality(pose_sequence: List[PoseFrame], total_sampled_frames: int) -> QualityReport:
    if total_sampled_frames == 0:
        return QualityReport(0.0, 0.0, 0, 0, False, "LOW", "No frames could be sampled from the video.")

    valid_frames = [pf for pf in pose_sequence if pf.visibility_score >= REQUIRED_VISIBILITY_THRESHOLD]
    valid_ratio = len(valid_frames) / total_sampled_frames

    if not valid_frames:
        return QualityReport(0.0, valid_ratio, total_sampled_frames, 0, False, "LOW",
                              "No frames had a clearly visible, full body.")

    avg_visibility = float(np.mean([pf.visibility_score for pf in valid_frames]))
    pose_quality_score = round(float(np.clip(avg_visibility * min(1.0, valid_ratio / settings.MIN_VALID_FRAME_RATIO), 0, 1)), 3)

    sufficient = valid_ratio >= settings.MIN_VALID_FRAME_RATIO

    if not sufficient:
        return QualityReport(
            pose_quality_score, valid_ratio, total_sampled_frames, len(valid_frames), False, "LOW",
            "Unable to perform reliable analysis. Please upload a video where the full body is visible.",
        )

    if pose_quality_score >= 0.8 and valid_ratio >= 0.7:
        reliability = "HIGH"
    elif pose_quality_score >= 0.6:
        reliability = "MEDIUM"
    else:
        reliability = "LOW"

    return QualityReport(pose_quality_score, valid_ratio, total_sampled_frames, len(valid_frames), True, reliability)
