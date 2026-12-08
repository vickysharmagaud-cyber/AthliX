# Setup Guide

See the root `README.md` Quick Start first. This doc covers detail and
troubleshooting for each step.

## MySQL
Create an empty database and a user with full privileges on it:
```sql
CREATE DATABASE athlix CHARACTER SET utf8mb4;
CREATE USER 'athlix_user'@'%' IDENTIFIED BY 'athlix_pass';
GRANT ALL PRIVILEGES ON athlix.* TO 'athlix_user'@'%';
FLUSH PRIVILEGES;
```
Put the resulting connection string in `backend/.env` as `DATABASE_URL`, e.g.
`mysql+pymysql://athlix_user:athlix_pass@localhost:3306/athlix`.

## Backend virtual environment
`mediapipe`, `opencv-python-headless`, and `xgboost` are large binary wheels.
On Apple Silicon / ARM, make sure you're on Python 3.11 (not 3.13) for the
pinned `mediapipe` version to have a prebuilt wheel.

## Pose model weights
`backend/app/ai/pose/detector.py` loads `.task` files from
`backend/app/ai/pose/weights/`. These are binary assets and are NOT committed
to the repo — run `scripts/download_pose_models.sh` once (requires internet).
If you're in an offline environment, download them manually from
https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker and place
them at:
- `backend/app/ai/pose/weights/pose_landmarker_full.task`
- `backend/app/ai/pose/weights/pose_landmarker_heavy.task` (optional)

## Migrations
Alembic is wired to `app.db.base.Base.metadata` (every model in
`backend/app/models/__init__.py` is auto-discovered). First-time setup:
```bash
cd backend
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```
After changing any SQLAlchemy model, always add a new migration:
```bash
alembic revision --autogenerate -m "describe your change"
alembic upgrade head
```

## Frontend
`frontend/.env` must point `VITE_API_BASE_URL` at your backend
(`http://localhost:8000/api/v1` by default). CORS is controlled by the
backend's `CORS_ORIGINS` env var — keep them in sync.

## Common issues
See `docs/troubleshooting.md`.
