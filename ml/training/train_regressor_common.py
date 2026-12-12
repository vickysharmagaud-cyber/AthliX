"""Shared training routine for the three XGBRegressor score models (section 29)."""
import os
import sys

import pandas as pd
import xgboost as xgb

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))   # ml/ -> `evaluation` package

from model_io import save_artifact  # noqa: E402
from evaluation.evaluate_regression import evaluate  # noqa: E402

MODELS_ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "models")


def _xy(df: pd.DataFrame, label_col: str):
    feature_cols = [c for c in df.columns if c.startswith("feat__")]
    X = df[feature_cols].values
    y = df[label_col].values
    return X, y, feature_cols


def train_score_model(model_name: str, label_col: str, dataset_dir: str, is_demo: bool):
    train_df = pd.read_csv(os.path.join(dataset_dir, "train.csv"))
    val_df = pd.read_csv(os.path.join(dataset_dir, "val.csv"))
    test_df = pd.read_csv(os.path.join(dataset_dir, "test.csv"))

    X_train, y_train, feature_cols = _xy(train_df, label_col)
    X_val, y_val, _ = _xy(val_df, label_col)
    X_test, y_test, _ = _xy(test_df, label_col)
    clean_names = [c.replace("feat__", "") for c in feature_cols]

    dtrain = xgb.DMatrix(X_train, label=y_train, feature_names=clean_names)
    dval = xgb.DMatrix(X_val, label=y_val, feature_names=clean_names)
    dtest = xgb.DMatrix(X_test, label=y_test, feature_names=clean_names)

    params = {"objective": "reg:squarederror", "max_depth": 5, "eta": 0.1, "eval_metric": "rmse", "seed": 42}
    booster = xgb.train(
        params, dtrain, num_boost_round=200,
        evals=[(dtrain, "train"), (dval, "val")],
        early_stopping_rounds=20, verbose_eval=False,
    )

    y_pred = booster.predict(dtest)
    metrics = evaluate(y_test, y_pred)

    dataset_version = os.path.basename(os.path.normpath(dataset_dir))
    save_artifact(
        MODELS_ROOT, model_name, booster, clean_names,
        feature_schema_version=str(train_df["feature_schema_version"].iloc[0]),
        training_dataset_version=dataset_version, metrics=metrics,
        model_type="regressor", is_demo=is_demo, xgb_params=params,
    )
