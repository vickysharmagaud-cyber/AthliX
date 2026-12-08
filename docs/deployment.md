# Deployment Notes

This repo ships as a local-first MVP (section 90/108). Notes for hardening it:

- **Workers**: swap FastAPI `BackgroundTasks` for Celery + Redis (or RQ) once
  analysis volume grows — `analysis_service.start_analysis_job(video_id)`
  already takes only a primitive id and opens its own DB session, so this is
  a small, isolated change (see `docs/architecture.md`).
- **Storage**: implement `app/storage/interface.py::StorageBackend` against
  S3/MinIO/GCS for production; `LocalStorage` is dev-only.
- **Secrets**: never commit `.env`; set `JWT_SECRET_KEY`, `DATABASE_URL` etc.
  via your platform's secret manager.
- **CORS**: set `CORS_ORIGINS` to your real frontend domain(s) only.
- **GPU**: CPU inference works out of the box (section 90); MediaPipe/XGBoost
  can use GPU/CUDA later without changing the API surface.
- **Migrations**: run `alembic upgrade head` as a release step, not
  automatically on every app boot.
- **Model rollout**: `model_versions.is_active` plus `POST
  /admin/models/activate` lets you track which version is "current" in the
  DB; `ModelManager` picks the highest version directory on disk at process
  start — for a zero-downtime rollout, deploy the new artifact directory
  first, then roll pods/processes.
