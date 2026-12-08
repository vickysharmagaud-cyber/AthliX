# Architecture

## Layers (strict separation — section 102)
- **Presentation**: React SPA (`frontend/`). Never imports backend code.
- **API**: FastAPI routers (`backend/app/api/v1/*`). Thin — validates input via
  Pydantic, calls services, returns schemas. No business logic here.
- **Business logic**: `backend/app/services/*`. Talks to the DB and to the AI
  pipeline; never imported by the AI layer (keeps AI testable/DB-free).
- **AI**: `backend/app/ai/*`. Pure functions over pose/feature data. Does not
  import SQLAlchemy or touch the network. `app/ai/pipeline.py` is the single
  orchestration entrypoint services call.
- **Database**: SQLAlchemy models (`backend/app/models/*`) + Alembic migrations.
- **Storage**: `backend/app/storage/*` — swappable interface; `LocalStorage`
  today, S3/MinIO later, without changing callers.

## Request flow (video upload → dashboard)
1. `POST /api/v1/videos/upload` saves the file via `StorageBackend`, inspects
   it with OpenCV, creates `Video` + `AnalysisJob` (status=QUEUED), and
   schedules `analysis_service.start_analysis_job` as a FastAPI `BackgroundTask`.
2. `start_analysis_job` opens its own DB session (never reuses the request's),
   moves the job through `VALIDATING → EXTRACTING_POSE → EXTRACTING_FEATURES →
   RUNNING_ML → GENERATING_EXPLANATION → GENERATING_FEEDBACK → SAVING_RESULTS →
   COMPLETED`, calling `app.ai.pipeline.run_full_pipeline` (pure/DB-free).
3. The frontend polls `GET /analyses/{job_id}/status` (see
   `frontend/src/hooks/useAnalysis.js`) until `COMPLETED`/`FAILED`, then loads
   `GET /analyses/{analysis_id}/report`.
4. The report contract matches the spec's section 68 JSON shape exactly (see
   `backend/app/services/feedback_service.py`).

## Why BackgroundTasks now, Celery later
`analysis_service.start_analysis_job(video_id)` takes only a primitive id and
opens its own session — it has no dependency on the FastAPI request/response
cycle. Swapping `background_tasks.add_task(...)` in `app/api/v1/videos.py` for
`celery_app.send_task(...)` is the only change needed to move to a real worker
queue; nothing in the service or AI layers needs to change.

## Extensibility to bowling/other sports (section 100-101)
Cricket-specific logic lives under `app/ai/cricket/batting/` (currently thin —
the shared `app/ai/features/*` and `app/ai/models/*` modules are already
sport-agnostic in shape). Adding bowling means: new feature extractors under
`app/ai/cricket/bowling/`, new XGBoost models trained the same way via
`ml/training/train_*.py`, and new DB rows in `model_versions` — no changes to
the auth, video, storage, or scouting layers.
