# Troubleshooting

**"ML_MODEL_NOT_AVAILABLE" on every analysis**
No model artifact exists under `models/<name>/v1/`. Either train the demo
bootstrap models (see README Quick Start step 4) or train on real labeled
data (`docs/model_training.md`).

**"MODEL_FEATURE_SCHEMA_MISMATCH"**
The feature pipeline (`FEATURE_SCHEMA_VERSION` in
`backend/app/ai/features/normalization.py`) was changed after a model was
trained. Retrain the model against the current pipeline, or bump the model's
`feature_schema_version` only if you're certain the feature *meaning* hasn't
changed (not recommended).

**"Unable to perform reliable analysis..." on every upload**
Pose quality is below `MIN_VALID_FRAME_RATIO`. Usually caused by: the person
partially out of frame, poor lighting, or a camera angle where limbs overlap.
Try a side-on, well-lit, full-body shot.

**MediaPipe fails to load / `PoseDetectorUnavailable`**
The `.task` weight file is missing — run `scripts/download_pose_models.sh` or
place the files manually (see `docs/setup.md`).

**CORS errors in the browser console**
`backend/.env`'s `CORS_ORIGINS` must include the exact origin the frontend is
served from (protocol + host + port), comma-separated for multiple origins.

**Alembic autogenerate produces an empty migration**
Make sure `import app.models` actually runs before `Base.metadata` is read —
check `backend/alembic/env.py` imports `app.models` (it does by default).

**Uploads succeed but analysis never starts**
Check the backend process logs (`backend/logs/athlix.log`) — BackgroundTasks
run in-process, so if uvicorn is running with `--reload` and restarts mid-job,
the job will be left stuck at PROCESSING. This is a known MVP limitation of
BackgroundTasks — moving to Celery removes it (see `docs/architecture.md`).

**AI coaching says "not enabled on this server"**
`XAI_API_KEY` or `XAI_MODEL` is empty in `backend/.env`, or `LLM_FEEDBACK_ENABLED=false`. Set them and restart uvicorn.

**AI coaching fails with a "configuration problem" message**
The key was rejected (`LLM_AUTH_FAILED`) or the model id is unknown (`LLM_MODEL_NOT_FOUND`). Check
`backend/logs/athlix.log`, the key in https://console.x.ai, and the model list at https://docs.x.ai/developers/models.

**`relation analysis_feedback` / table missing**
Run `alembic upgrade head` (migration `c3e5a7b9d1f4`).

**Footwork / bat swing / balance scores are empty ("—")**
No ML model exists yet (`models/<name>/v1/` is empty in a fresh checkout). Run `python scripts/train_demo_models.py`
from the project root, check `http://localhost:8000/health` shows `models_loaded: true` for all four, then upload a
NEW video - analyses saved earlier keep the scores they were created with.
