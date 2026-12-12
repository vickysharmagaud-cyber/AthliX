"""
ModelManager (section 36). Loads each model's artifact + metadata.json once at
startup. Never retrains during a request (section 36/75). If an artifact is
missing, predict() raises ModelUnavailableError rather than fabricating output
(section 113) — the caller (analysis_service) turns that into an explicit
ML_MODEL_NOT_AVAILABLE API response.
"""
import json
import os
import time
from dataclasses import dataclass
from typing import Optional

import numpy as np
import xgboost as xgb

from app.core.config import settings
from app.core.exceptions import ModelUnavailableError, SchemaMismatchError
from app.core.logging import logger

MODEL_NAMES = ["shot_classifier", "footwork", "bat_swing", "balance"]


@dataclass
class LoadedModel:
    name: str
    version: str
    booster: xgb.Booster
    feature_list: list[str]
    feature_schema_version: str
    metrics: dict
    classes: Optional[list[str]] = None
    model_type: str = "regressor"  # "classifier" | "regressor"
    is_demo: bool = False


class ModelManager:
    def __init__(self, model_dir: str | None = None):
        self.model_dir = model_dir or settings.MODEL_DIR
        self._models: dict[str, LoadedModel] = {}
        self._last_attempt: dict[str, float] = {}

    def load_all(self) -> None:
        for name in MODEL_NAMES:
            try:
                self._models[name] = self._load_active_version(name)
                logger.info(f"Loaded model '{name}' v{self._models[name].version}")
            except ModelUnavailableError as e:
                logger.warning(f"Model '{name}' not available: {e}")

    def _active_version_dir(self, name: str) -> str:
        # Convention: models/<name>/active -> a symlink or plain file pointing at a version,
        # falling back to the highest v* directory found.
        base = os.path.join(self.model_dir, name)
        if not os.path.isdir(base):
            raise ModelUnavailableError(f"No model directory for '{name}'.", code="ML_MODEL_NOT_AVAILABLE")
        versions = sorted([d for d in os.listdir(base) if d.startswith("v")], reverse=True)
        if not versions:
            raise ModelUnavailableError(f"No trained version found for '{name}'.", code="ML_MODEL_NOT_AVAILABLE")
        return os.path.join(base, versions[0])

    def _load_active_version(self, name: str) -> LoadedModel:
        version_dir = self._active_version_dir(name)
        model_path = os.path.join(version_dir, "model.json")
        meta_path = os.path.join(version_dir, "metadata.json")
        if not os.path.exists(model_path) or not os.path.exists(meta_path):
            raise ModelUnavailableError(f"Artifact files missing for '{name}'.", code="ML_MODEL_NOT_AVAILABLE")

        with open(meta_path) as f:
            meta = json.load(f)

        booster = xgb.Booster()
        booster.load_model(model_path)

        return LoadedModel(
            name=name,
            version=meta.get("version", os.path.basename(version_dir)),
            booster=booster,
            feature_list=meta["feature_list"],
            feature_schema_version=meta.get("feature_schema_version", "unknown"),
            metrics=meta.get("metrics", {}),
            classes=meta.get("classes"),
            model_type=meta.get("model_type", "regressor"),
            is_demo=meta.get("is_demo", False),
        )

    def _try_lazy_load(self, name: str) -> None:
        """A model trained AFTER the server started is picked up automatically (checked at most every 5 s),
        so no restart is needed. Failure just means it is still unavailable."""
        if name in self._models or time.monotonic() - self._last_attempt.get(name, -1e9) < 5.0:
            return
        self._last_attempt[name] = time.monotonic()
        try:
            self._models[name] = self._load_active_version(name)
            logger.info(f"Loaded model '{name}' v{self._models[name].version} (picked up after startup)")
        except ModelUnavailableError:
            pass

    def is_available(self, name: str) -> bool:
        self._try_lazy_load(name)
        return name in self._models

    def get(self, name: str) -> LoadedModel:
        self._try_lazy_load(name)
        if name not in self._models:
            raise ModelUnavailableError(
                f"Model '{name}' has not been trained yet. Train it via ml/training/train_{name}.py "
                f"and place the artifact under models/{name}/v1/.",
                code="ML_MODEL_NOT_AVAILABLE",
            )
        return self._models[name]

    def check_schema(self, name: str, current_schema_version: str) -> None:
        model = self.get(name)
        if model.feature_schema_version != current_schema_version:
            raise SchemaMismatchError(
                f"Model '{name}' expects feature schema {model.feature_schema_version} but the "
                f"current feature pipeline produces {current_schema_version}.",
            )

    def predict_regressor(self, name: str, features: dict) -> float:
        model = self.get(name)
        self.check_schema(name, settings.FEATURE_SCHEMA_VERSION)
        vector = np.array([[features[f] for f in model.feature_list]], dtype=float)
        dmatrix = xgb.DMatrix(vector, feature_names=model.feature_list)
        pred = float(model.booster.predict(dmatrix)[0])
        return float(np.clip(pred, 0, 100))

    def predict_classifier(self, name: str, features: dict) -> tuple[str, float, dict]:
        model = self.get(name)
        self.check_schema(name, settings.FEATURE_SCHEMA_VERSION)
        vector = np.array([[features[f] for f in model.feature_list]], dtype=float)
        dmatrix = xgb.DMatrix(vector, feature_names=model.feature_list)
        probs = model.booster.predict(dmatrix)[0]
        class_probs = {cls: float(p) for cls, p in zip(model.classes, probs)}
        top_class = max(class_probs, key=class_probs.get)
        return top_class, class_probs[top_class], class_probs


model_manager = ModelManager()
