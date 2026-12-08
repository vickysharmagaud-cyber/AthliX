# Feature Engineering Reference

Schema version: see `FEATURE_SCHEMA_VERSION` in
`backend/app/ai/features/normalization.py` (currently `1.0`). Every stored
feature row (`analysis_features` table) and every trained model's metadata
records the schema version it was produced/trained against — see section 84
("MODEL_FEATURE_SCHEMA_MISMATCH") for why this matters.

All features are normalized relative to torso scale (shoulder-center to
hip-center distance) — see `normalization.py` — so results are less sensitive
to how far the camera is from the player.

## Groups
- **ANGLE** (`angles.py`): elbow/knee/hip angles (L/R), shoulder angle, trunk
  lean — each reduced to mean/min/max/std/range/peak/time-of-peak/velocity/
  acceleration across the active shot window.
- **FOOTWORK** (`footwork.py`): front/back foot displacement, stride length,
  stance width, initial-movement timing. Explicitly documented as *movement
  proxies* — pose estimation cannot measure ground-reaction force or weight
  transfer directly (section 22).
- **BALANCE** (`balance.py`): head displacement from shoulder-center
  (normalized), knee symmetry, hip/shoulder alignment, trunk lean, ankle
  stability.
- **SWING** (`swing.py`): elbow-angle-change, wrist speed, shoulder-rotation
  proxy, hand displacement, swing duration, peak "angular velocity" proxy.
  No bat is detected/tracked in v1 — these are body-motion proxies only
  (section 24); a `Bat Detection` module would be a separate addition.
- **TEMPORAL** (`timing.py`): total/active/backswing/forward-swing/follow-
  through durations, relative peak-speed timing.

## Adding a new feature
1. Add the extraction logic to the relevant `app/ai/features/*.py` module —
   keep it a pure function taking a pose sequence and returning `{name: value}`.
2. It's automatically included in `build_feature_vector()`
   (`app/ai/features/pipeline.py`) since that function just merges every
   group's dict.
3. Bump `FEATURE_SCHEMA_VERSION` and retrain all models — old model artifacts
   will correctly start raising `MODEL_FEATURE_SCHEMA_MISMATCH` rather than
   silently using a wrong feature order.
