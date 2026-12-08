"""
Builds ml/datasets/processed/bootstrap_dataset.csv by running REAL feature
extraction (app.ai.features.pipeline.build_feature_vector) over SYNTHETIC
pose sequences (synthetic_motion.py). See that module's docstring for why
this is a demo/baseline dataset, not a substitute for real labeled data.

Usage:
    python ml/training/generate_bootstrap_dataset.py --n-per-shot 200
"""
import argparse
import os
import random
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))

from app.ai.features.pipeline import build_feature_vector, FEATURE_SCHEMA_VERSION_CURRENT  # noqa: E402
from synthetic_motion import SHOT_TYPES, SyntheticQuality, generate_sequence, sample_labels  # noqa: E402

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "..", "datasets", "processed", "bootstrap_dataset.csv")
N_PLAYERS = 24  # synthetic "players" for player-grouped splitting (section 32/33)


def main(n_per_shot: int, seed: int):
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    rows = []
    sample_id = 0
    video_id = 10_000

    for shot_type in SHOT_TYPES:
        for _ in range(n_per_shot):
            quality = SyntheticQuality(
                footwork_quality=float(np_rng.uniform(0.2, 1.0)),
                swing_quality=float(np_rng.uniform(0.2, 1.0)),
                balance_quality=float(np_rng.uniform(0.2, 1.0)),
                head_stability_quality=float(np_rng.uniform(0.2, 1.0)),
            )
            sequence = generate_sequence(shot_type, quality, seed=rng.randint(0, 10_000_000))
            features = build_feature_vector(sequence, fps=15.0)
            labels = sample_labels(quality, rng)

            player_id = rng.randint(1, N_PLAYERS)  # grouped split key
            row = {
                "sample_id": sample_id,
                "video_id": video_id,
                "player_id": player_id,
                "shot_type": shot_type,
                "feature_schema_version": FEATURE_SCHEMA_VERSION_CURRENT,
                "is_demo": True,
                **labels,
                **{f"feat__{k}": v for k, v in features.items()},
            }
            rows.append(row)
            sample_id += 1
            video_id += 1

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Wrote {len(df)} synthetic/demo samples to {OUTPUT_PATH}")
    print("This dataset is SYNTHETIC (bootstrap/demo). Replace with real, coach-labeled")
    print("video data (see docs/model_training.md) before relying on it for production scores.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n-per-shot", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    main(args.n_per_shot, args.seed)
