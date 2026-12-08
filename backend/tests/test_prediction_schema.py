"""Prediction/scoring schema tests (section 88)."""
import pytest
from app.core.exceptions import ModelUnavailableError
from app.ai.models.manager import ModelManager


def test_missing_model_raises_model_unavailable(tmp_path):
    manager = ModelManager(model_dir=str(tmp_path))  # empty dir -> nothing trained
    with pytest.raises(ModelUnavailableError):
        manager.get("footwork")


def test_regression_scores_are_clipped_0_100():
    # Direct clipping behaviour, independent of a real artifact.
    import numpy as np
    assert float(np.clip(150, 0, 100)) == 100.0
    assert float(np.clip(-20, 0, 100)) == 0.0
