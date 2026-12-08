"""
Extracts and caches MediaPipe pose sequences for a directory of REAL labeled
videos (section 32/74). Expects ml/datasets/labels/labels.csv with columns:
video_id,video_path,player_id,shot_type,footwork_score,bat_swing_score,
balance_score,timing_score,head_stability_score

Usage:
    python ml/extraction/extract_pose.py --labels ml/datasets/labels/labels.csv \
        --out ml/datasets/processed/pose_cache
"""
import argparse
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))

from app.ai.pose.processor import extract_pose_sequence  # noqa: E402


def main(labels_path: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    df = pd.read_csv(labels_path)

    for _, row in df.iterrows():
        cache_path = os.path.join(out_dir, f"video_{row.video_id}.json")
        if os.path.exists(cache_path):
            continue
        sequence = extract_pose_sequence(row.video_path)
        serializable = [
            {
                "frame_index": pf.frame_index, "timestamp_ms": pf.timestamp_ms,
                "visibility_score": pf.visibility_score,
                "landmarks": [lm.__dict__ for lm in pf.landmarks],
            }
            for pf in sequence
        ]
        with open(cache_path, "w") as f:
            json.dump(serializable, f)
        print(f"video_id={row.video_id}: cached {len(sequence)} pose frames -> {cache_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--labels", default="ml/datasets/labels/labels.csv")
    parser.add_argument("--out", default="ml/datasets/processed/pose_cache")
    args = parser.parse_args()
    main(args.labels, args.out)
