"""
Player-grouped train/validation/test split (sections 32-33). All samples
from the same player_id (and therefore the same source video) stay in the
same split to avoid leakage.
"""
import argparse
import os

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit


def grouped_split(df: pd.DataFrame, group_col: str, train_size: float, val_size: float, seed: int):
    gss1 = GroupShuffleSplit(n_splits=1, train_size=train_size, random_state=seed)
    train_idx, rest_idx = next(gss1.split(df, groups=df[group_col]))
    train_df, rest_df = df.iloc[train_idx], df.iloc[rest_idx]

    relative_val = val_size / (1 - train_size)
    gss2 = GroupShuffleSplit(n_splits=1, train_size=relative_val, random_state=seed)
    val_idx, test_idx = next(gss2.split(rest_df, groups=rest_df[group_col]))
    val_df, test_df = rest_df.iloc[val_idx], rest_df.iloc[test_idx]

    return train_df, val_df, test_df


def main(input_path: str, output_dir: str, train_size: float, val_size: float, seed: int):
    df = pd.read_csv(input_path)
    train_df, val_df, test_df = grouped_split(df, "player_id", train_size, val_size, seed)

    os.makedirs(output_dir, exist_ok=True)
    train_df.to_csv(os.path.join(output_dir, "train.csv"), index=False)
    val_df.to_csv(os.path.join(output_dir, "val.csv"), index=False)
    test_df.to_csv(os.path.join(output_dir, "test.csv"), index=False)

    print(f"train={len(train_df)} val={len(val_df)} test={len(test_df)}  "
          f"(unique players: train={train_df.player_id.nunique()} val={val_df.player_id.nunique()} "
          f"test={test_df.player_id.nunique()})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="ml/datasets/processed/bootstrap_dataset.csv")
    parser.add_argument("--output-dir", default="ml/datasets/processed/split")
    parser.add_argument("--train-size", type=float, default=0.70)
    parser.add_argument("--val-size", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    main(args.input, args.output_dir, args.train_size, args.val_size, args.seed)
