"""Shared save/versioning helper for all train_*.py scripts (section 35)."""
import json
import os
from datetime import datetime, timezone


def next_version_dir(models_root: str, model_name: str) -> tuple[str, str]:
    base = os.path.join(models_root, model_name)
    os.makedirs(base, exist_ok=True)
    existing = [d for d in os.listdir(base) if d.startswith("v") and d[1:].isdigit()]
    next_n = max([int(d[1:]) for d in existing], default=0) + 1
    version = f"v{next_n}"
    version_dir = os.path.join(base, version)
    os.makedirs(version_dir, exist_ok=True)
    return version_dir, version


def save_artifact(models_root, model_name, booster, feature_list, feature_schema_version,
                   training_dataset_version, metrics, classes=None, model_type="regressor", is_demo=False,
                   xgb_params=None):
    version_dir, version = next_version_dir(models_root, model_name)
    booster.save_model(os.path.join(version_dir, "model.json"))

    metadata = {
        "model_name": model_name,
        "version": version,
        "training_date": datetime.now(timezone.utc).isoformat(),
        "feature_schema_version": feature_schema_version,
        "training_dataset_version": training_dataset_version,
        "metrics": metrics,
        "feature_list": feature_list,
        "xgboost_params": xgb_params or {},
        "classes": classes,
        "model_type": model_type,
        "is_demo": is_demo,
    }
    with open(os.path.join(version_dir, "metadata.json"), "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Saved {model_name} {version} -> {version_dir}")
    print(f"  metrics: {metrics}")
    return version_dir, version
