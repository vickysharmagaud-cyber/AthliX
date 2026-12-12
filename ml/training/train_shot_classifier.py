"""
Trains the shot classifier (section 28). Reads the player-grouped
train/val/test split produced by ml/preprocessing/build_dataset.py.

Usage:
    python ml/training/train_shot_classifier.py --dataset-dir ml/datasets/processed/split
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
import xgboost as xgb

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))   # ml/ -> `evaluation` package

from model_io import save_artifact  # noqa: E402
from evaluation.evaluate_classifier import evaluate  # noqa: E402

MODELS_ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "models")


def _xy(df: pd.DataFrame, classes: list[str]):
    feature_cols = [c for c in df.columns if c.startswith("feat__")]
    X = df[feature_cols].values
    y = df["shot_type"].map({c: i for i, c in enumerate(classes)}).values
    return X, y, feature_cols


def main(dataset_dir: str, is_demo: bool):
    train_df = pd.read_csv(os.path.join(dataset_dir, "train.csv"))
    val_df = pd.read_csv(os.path.join(dataset_dir, "val.csv"))
    test_df = pd.read_csv(os.path.join(dataset_dir, "test.csv"))

    classes = sorted(train_df["shot_type"].unique().tolist())
    X_train, y_train, feature_cols = _xy(train_df, classes)
    X_val, y_val, _ = _xy(val_df, classes)
    X_test, y_test, _ = _xy(test_df, classes)

    clean_names = [c.replace("feat__", "") for c in feature_cols]

    dtrain = xgb.DMatrix(X_train, label=y_train, feature_names=clean_names)
    dval = xgb.DMatrix(X_val, label=y_val, feature_names=clean_names)
    dtest = xgb.DMatrix(X_test, label=y_test, feature_names=clean_names)

    params = {
        "objective": "multi:softprob",
        "num_class": len(classes),
        "max_depth": 5,
        "eta": 0.1,
        "eval_metric": "mlogloss",
        "seed": 42,
    }
    booster = xgb.train(
        params, dtrain, num_boost_round=200,
        evals=[(dtrain, "train"), (dval, "val")],
        early_stopping_rounds=20, verbose_eval=False,
    )

    probs = booster.predict(dtest)
    y_pred = np.argmax(probs, axis=1)
    metrics = evaluate(y_test, y_pred, list(range(len(classes))))
    metrics["class_names"] = classes
    metrics["per_class"] = {classes[int(k)]: v for k, v in metrics["per_class"].items()}

    dataset_version = os.path.basename(os.path.normpath(dataset_dir))
    save_artifact(
        MODELS_ROOT, "shot_classifier", booster, clean_names,
        feature_schema_version=str(train_df["feature_schema_version"].iloc[0]),
        training_dataset_version=dataset_version, metrics=metrics, classes=classes,
        model_type="classifier", is_demo=is_demo, xgb_params=params,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-dir", default="ml/datasets/processed/split")
    parser.add_argument("--not-demo", action="store_true", help="Set once trained on real, coach-labeled data.")
    args = parser.parse_args()
    main(args.dataset_dir, is_demo=not args.not_demo)
