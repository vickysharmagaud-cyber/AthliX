# CV + ML Pipeline

```
Video → OpenCV frame sampling (TARGET_FPS) → MediaPipe Pose Landmarker
      → 33-landmark pose per sampled frame → quality filtering
      → movement-based active-shot-window segmentation
      → feature engineering (angles/footwork/balance/swing/temporal)
      → XGBoost (shot classifier + 3 score regressors)
      → SHAP TreeExplainer
      → rule-based feedback engine → drill recommendations
```

Code map:
- `backend/app/ai/pose/detector.py` — MediaPipe wrapper, `full`/`heavy` variant
- `backend/app/ai/pose/processor.py` — OpenCV frame sampling loop
- `backend/app/ai/pose/quality.py` — rejects videos with insufficient valid frames
- `backend/app/ai/features/*.py` — all feature extraction (pure functions)
- `backend/app/ai/models/manager.py` — loads/predicts with versioned XGBoost artifacts
- `backend/app/ai/explainability/shap_explainer.py` — SHAP TreeExplainer
- `backend/app/ai/feedback/engine.py` — deterministic weakness→drill mapping
- `backend/app/ai/pipeline.py` — orchestrates all of the above

## Why movement-based segmentation, not fixed frame windows
A player may start moving at any point in the clip. `app/ai/features/timing.py`
`segment_active_window()` finds the interval where wrist speed rises well
above its baseline and uses that as the "shot" window for feature extraction,
rather than assuming e.g. "the shot is always in the middle 2 seconds." This
is a documented v1 heuristic — section 19 explicitly allows replacing it with
a dedicated temporal action detector later without touching anything
downstream (the feature pipeline just receives a different active window).

## Resource management
`PoseDetector` and OpenCV's `VideoCapture` are always closed in `finally`
blocks (`processor.py`) so repeated uploads don't leak file handles or GPU/CPU
delegate resources — the model itself is loaded lazily and once per detector
instance, never per-frame.
