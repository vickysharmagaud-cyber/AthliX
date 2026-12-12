"""Model auto-reload after training + the derived (formula) scores. Needs the full backend dependencies."""
from types import SimpleNamespace

import pytest

for _mod in ("fastapi", "pydantic_settings", "loguru", "cv2", "xgboost", "shap"):
    pytest.importorskip(_mod)

from app.ai.models import manager as manager_module  # noqa: E402
from app.ai.models.manager import ModelManager  # noqa: E402
from app.ai.pipeline import _derive_head_stability_score  # noqa: E402
from app.core.exceptions import ModelUnavailableError  # noqa: E402


def test_model_trained_after_startup_is_picked_up_without_restart(monkeypatch):
    mm = ModelManager(model_dir="does-not-matter")
    state = {"trained": False}

    def fake_load(name):
        if not state["trained"]:
            raise ModelUnavailableError("not trained yet", code="ML_MODEL_NOT_AVAILABLE")
        return SimpleNamespace(version="v1")

    monkeypatch.setattr(mm, "_load_active_version", fake_load)
    assert mm.is_available("footwork") is False
    state["trained"] = True
    assert mm.is_available("footwork") is False          # re-scan is throttled (5 s) ...
    mm._last_attempt.clear()
    assert mm.is_available("footwork") is True           # ... and succeeds once it is allowed


def test_missing_model_still_raises_clear_error(tmp_path):
    with pytest.raises(ModelUnavailableError):
        ModelManager(model_dir=str(tmp_path)).get("footwork")


def test_head_stability_rewards_a_steady_head_and_is_not_zero_for_everyone():
    assert _derive_head_stability_score({"head_displacement_std": 0.0}) == 100.0
    steady = _derive_head_stability_score({"head_displacement_std": 0.01})
    shaky = _derive_head_stability_score({"head_displacement_std": 0.07})
    assert steady > shaky > 0
    assert _derive_head_stability_score({"head_displacement_std": 0.5}) == 0.0
    # the (constant) neck length must not drive the score any more
    assert _derive_head_stability_score({"head_displacement_mean": 0.4, "head_displacement_std": 0.01}) == steady


def test_head_stability_without_data_is_neutral_not_fabricated_extreme():
    assert _derive_head_stability_score({}) == 50.0
