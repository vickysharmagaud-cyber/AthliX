"""
Synthetic batting-motion generator used ONLY to bootstrap the ML pipeline
before real labeled coach-graded video data is available (see section 105 —
"ground-truth performance labels must come from qualified coaches / properly
labeled datasets" — this module produces neither; it is a clearly-marked
DEMO/BASELINE dataset generator, not a source of real training labels).

It builds synthetic PoseFrame sequences (the same PoseFrame/LandmarkPoint
types the real MediaPipe pipeline produces) so that the REAL feature-
extraction code in app/ai/features/* runs unchanged. Only the underlying
"motion" is fabricated — plausible joint trajectories for five shot types,
perturbed by quality parameters that also become the regression labels.

Every row produced here is written with is_demo=True and must never be
presented to end users as a professionally graded prediction.
"""
import random
from dataclasses import dataclass

import numpy as np

from app.ai.pose.detector import PoseFrame, LandmarkPoint, IMPORTANT_LANDMARKS

SHOT_TYPES = ["Cover Drive", "Straight Drive", "Defensive Shot", "Pull Shot", "Cut Shot"]

# Base (neutral stance) normalized landmark positions, roughly image-coordinate-like
# (x in [0,1] left->right, y in [0,1] top->bottom). Loosely anatomical, not real capture.
BASE_POSE = {
    "NOSE": (0.50, 0.20),
    "LEFT_SHOULDER": (0.42, 0.30), "RIGHT_SHOULDER": (0.58, 0.30),
    "LEFT_ELBOW": (0.36, 0.42), "RIGHT_ELBOW": (0.64, 0.40),
    "LEFT_WRIST": (0.32, 0.52), "RIGHT_WRIST": (0.60, 0.50),
    "LEFT_HIP": (0.45, 0.55), "RIGHT_HIP": (0.55, 0.55),
    "LEFT_KNEE": (0.44, 0.72), "RIGHT_KNEE": (0.56, 0.72),
    "LEFT_ANKLE": (0.43, 0.90), "RIGHT_ANKLE": (0.57, 0.90),
    "LEFT_HEEL": (0.42, 0.93), "RIGHT_HEEL": (0.58, 0.93),
    "LEFT_FOOT_INDEX": (0.40, 0.95), "RIGHT_FOOT_INDEX": (0.60, 0.95),
}

# Per-shot-type swing amplitude/phase templates (arbitrary but distinct -> classifiable).
SHOT_TEMPLATES = {
    "Cover Drive":     dict(wrist_amp=0.22, wrist_phase=0.0,  stride_amp=0.10, trunk_rot=0.15),
    "Straight Drive":  dict(wrist_amp=0.18, wrist_phase=0.05, stride_amp=0.06, trunk_rot=0.08),
    "Defensive Shot":  dict(wrist_amp=0.08, wrist_phase=0.10, stride_amp=0.04, trunk_rot=0.04),
    "Pull Shot":       dict(wrist_amp=0.26, wrist_phase=-0.15, stride_amp=0.03, trunk_rot=0.30),
    "Cut Shot":        dict(wrist_amp=0.20, wrist_phase=-0.10, stride_amp=0.02, trunk_rot=0.22),
}


@dataclass
class SyntheticQuality:
    footwork_quality: float   # 0..1, higher = cleaner stride/foot movement
    swing_quality: float      # 0..1, higher = smoother/straighter swing
    balance_quality: float    # 0..1, higher = more stable head/hips
    head_stability_quality: float  # 0..1


def _lm(name, x, y, visibility=0.95) -> LandmarkPoint:
    return LandmarkPoint(name=name, x=float(x), y=float(y), z=0.0, visibility=visibility, presence=visibility)


def generate_sequence(shot_type: str, quality: SyntheticQuality, n_frames: int = 45, fps: float = 15.0,
                       seed: int | None = None) -> list[PoseFrame]:
    rng = np.random.default_rng(seed)
    template = SHOT_TEMPLATES[shot_type]

    footwork_noise = (1 - quality.footwork_quality) * 0.05
    swing_noise = (1 - quality.swing_quality) * 0.05
    balance_noise = (1 - quality.balance_quality) * 0.04
    head_noise = (1 - quality.head_stability_quality) * 0.05

    frames = []
    for i in range(n_frames):
        t = i / n_frames  # 0..1 progress through the shot
        swing_phase = np.sin(2 * np.pi * (t - template["wrist_phase"]))

        points = {}
        for name, (bx, by) in BASE_POSE.items():
            dx = dy = 0.0

            if name in ("LEFT_WRIST", "RIGHT_WRIST", "LEFT_ELBOW", "RIGHT_ELBOW"):
                dx += template["wrist_amp"] * swing_phase
                dx += rng.normal(0, swing_noise)
                dy += rng.normal(0, swing_noise * 0.5)

            if name in ("LEFT_FOOT_INDEX", "LEFT_ANKLE", "LEFT_HEEL"):
                dx += template["stride_amp"] * min(t * 2, 1.0)
                dx += rng.normal(0, footwork_noise)

            if name in ("LEFT_SHOULDER", "RIGHT_SHOULDER"):
                sign = 1 if name == "LEFT_SHOULDER" else -1
                dx += sign * template["trunk_rot"] * swing_phase * 0.3
                dx += rng.normal(0, balance_noise)

            if name in ("LEFT_HIP", "RIGHT_HIP"):
                dx += rng.normal(0, balance_noise * 0.5)

            if name == "NOSE":
                dx += rng.normal(0, head_noise)
                dy += rng.normal(0, head_noise * 0.5)

            points[name] = (bx + dx, by + dy)

        landmarks = [_lm(name, x, y) for name, (x, y) in points.items() if name in IMPORTANT_LANDMARKS]
        frames.append(PoseFrame(
            frame_index=i, timestamp_ms=int(i / fps * 1000),
            visibility_score=float(np.mean([lm.visibility for lm in landmarks])),
            landmarks=landmarks,
        ))
    return frames


def sample_labels(quality: SyntheticQuality, rng: random.Random) -> dict:
    """Rule-derived labels FROM the same quality parameters used to generate the
    motion (not independent human grades) — this is what makes the dataset
    'bootstrap/demo' rather than a substitute for coach-labeled ground truth."""
    def score(q: float) -> float:
        return float(np.clip(q * 100 + rng.gauss(0, 4), 0, 100))

    return {
        "footwork_score": score(quality.footwork_quality),
        "bat_swing_score": score(quality.swing_quality),
        "balance_score": score(quality.balance_quality),
        "timing_score": score((quality.footwork_quality + quality.swing_quality) / 2),
        "head_stability_score": score(quality.head_stability_quality),
    }
