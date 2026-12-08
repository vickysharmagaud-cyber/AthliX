"""Regression evaluation (section 34): MAE/RMSE/R²."""
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def evaluate(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = r2_score(y_true, y_pred) if len(set(y_true)) > 1 else float("nan")
    return {"mae": float(mae), "rmse": rmse, "r2": float(r2), "n_test_samples": int(len(y_true))}
