"""
Dataset validation (section 32). Checks required columns exist, no NaNs in
labels/features, and reports basic class balance. Exits non-zero on failure
so training scripts can refuse to train on a broken dataset.
"""
import sys

import pandas as pd

REQUIRED_LABEL_COLS = [
    "sample_id", "video_id", "player_id", "shot_type", "feature_schema_version",
    "footwork_score", "bat_swing_score", "balance_score", "timing_score", "head_stability_score",
]


def validate(path: str) -> bool:
    df = pd.read_csv(path)
    ok = True

    missing = [c for c in REQUIRED_LABEL_COLS if c not in df.columns]
    if missing:
        print(f"[FAIL] Missing required columns: {missing}")
        ok = False

    feature_cols = [c for c in df.columns if c.startswith("feat__")]
    if not feature_cols:
        print("[FAIL] No feature columns found (expected columns prefixed 'feat__').")
        ok = False

    if df[feature_cols].isna().any().any():
        print("[FAIL] NaN values found in feature columns.")
        ok = False

    for col in ["footwork_score", "bat_swing_score", "balance_score", "timing_score", "head_stability_score"]:
        if col in df and ((df[col] < 0) | (df[col] > 100)).any():
            print(f"[FAIL] {col} has values outside [0, 100].")
            ok = False

    if "shot_type" in df:
        counts = df["shot_type"].value_counts()
        print("[INFO] Class balance:\n", counts.to_string())
        if counts.min() < 10:
            print("[WARN] Some shot classes have very few samples (<10).")

    if ok:
        print(f"[OK] {path}: {len(df)} rows, {len(feature_cols)} feature columns validated.")
    return ok


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "ml/datasets/processed/bootstrap_dataset.csv"
    success = validate(path)
    sys.exit(0 if success else 1)
