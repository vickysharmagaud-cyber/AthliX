"""
Converts cached pose sequences (from extract_pose.py) + labels.csv into the
same flat feature-dataset CSV format produced by generate_bootstrap_dataset.py,
so downstream build_dataset.py / train_*.py work unchanged on real data.

Usage:
    python ml/extraction/extract_features.py
"""
import argparse
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))

from app.ai.pose.detector import PoseFrame, LandmarkPoint  # noqa: E402
from app.ai.features.pipeline import build_feature_vector, FEATURE_SCHEMA_VERSION_CURRENT  # noqa: E402


def _load_cached_sequence(path: str) -> list[PoseFrame]:
    with open(path) as f:
        raw = json.load(f)
    frames = []
    for item in raw:
        landmarks = [LandmarkPoint(**lm) for lm in item["landmarks"]]
        frames.append(PoseFrame(item["frame_index"], item["timestamp_ms"], item["visibility_score"], landmarks))
    return frames


def main(labels_path: str, pose_cache_dir: str, out_path: str, fps: float):
    df = pd.read_csv(labels_path)
    rows = []
    for _, row in df.iterrows():
        cache_path = os.path.join(pose_cache_dir, f"video_{row.video_id}.json")
        if not os.path.exists(cache_path):
            print(f"[skip] no cached pose for video_id={row.video_id}; run extract_pose.py first.")
            continue
        sequence = _load_cached_sequence(cache_path)
        features = build_feature_vector(sequence, fps=fps)

        rows.append({
            "sample_id": row.video_id, "video_id": row.video_id, "player_id": row.player_id,
            "shot_type": row.shot_type, "feature_schema_version": FEATURE_SCHEMA_VERSION_CURRENT,
            "is_demo": False,
            "footwork_score": row.footwork_score, "bat_swing_score": row.bat_swing_score,
            "balance_score": row.balance_score, "timing_score": row.timing_score,
            "head_stability_score": row.head_stability_score,
            **{f"feat__{k}": v for k, v in features.items()},
        })

    out_df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    out_df.to_csv(out_path, index=False)
    print(f"Wrote {len(out_df)} real, coach-labeled samples -> {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--labels", default="ml/datasets/labels/labels.csv")
    parser.add_argument("--pose-cache", default="ml/datasets/processed/pose_cache")
    parser.add_argument("--out", default="ml/datasets/processed/real_dataset.csv")
    parser.add_argument("--fps", type=float, default=15.0)
    args = parser.parse_args()
    main(args.labels, args.pose_cache, args.out, args.fps)
