"""Trains the bat swing score model. Usage: python ml/training/train_bat_swing.py"""
import argparse
from train_regressor_common import train_score_model

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-dir", default="ml/datasets/processed/split")
    parser.add_argument("--not-demo", action="store_true")
    args = parser.parse_args()
    train_score_model("bat_swing", "bat_swing_score", args.dataset_dir, is_demo=not args.not_demo)
