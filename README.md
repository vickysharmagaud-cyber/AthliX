# AthliX

AI-powered cricket batting talent assessment, performance analysis & scouting platform.

A player uploads a short cricket batting video → OpenCV + MediaPipe extract pose
landmarks → cricket-specific biomechanical features are engineered → trained
XGBoost models predict shot type and performance scores → SHAP explains each
prediction → a rule-based feedback engine turns weaknesses into personalized
drills → a scout dashboard lets scouts discover, filter, and shortlist players.

**No random or fabricated scores are ever produced.** If a model hasn't been
trained yet, the API returns an explicit `ML_MODEL_NOT_AVAILABLE` status
instead of guessing (see `docs/model_training.md`).

## Architecture

```
React + Vite + Tailwind  →  REST API  →  FastAPI
                                            │
                    ┌───────────────────────┼───────────────────────┐
                    ▼                       ▼                       ▼
                 MySQL                Analysis Pipeline        Auth / RBAC
                                            │
                          OpenCV → MediaPipe → Feature Engine
                                            │
                                        XGBoost
                                            │
                                          SHAP
                                            │
                                    Feedback Engine
                                            │
                                          MySQL
                                            │
                                   React Dashboard
```

Full details in `docs/architecture.md`.

## Prerequisites

- Python 3.11+
- Node.js 20+
- MySQL 8.0 (or `docker compose up mysql`)
- ~2GB free disk for MediaPipe model files + Python ML deps

## Quick Start

### 1. Database
```bash
# Either run MySQL locally and create an empty `athlix` database, or:
docker compose up -d mysql
```

### 2. Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # then edit DATABASE_URL / JWT_SECRET_KEY

# Download MediaPipe pose model weights (~30MB, one-time, needs internet):
bash ../scripts/download_pose_models.sh

# Create the schema (first time only):
alembic revision --autogenerate -m "initial schema"
alembic upgrade head

# Seed demo accounts + drill catalog (no fake AI results are seeded):
python ../scripts/seed.py

uvicorn app.main:app --reload
```
API docs: http://localhost:8000/docs

### 3. Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
App: http://localhost:5173

### 4. (Optional) Train the ML models
Until you have real, coach-labeled cricket video, the platform will report
`ML_MODEL_NOT_AVAILABLE` for predictions. To exercise the full pipeline
end-to-end with a clearly-marked **demo/bootstrap** model:

```bash
cd ml/training
python generate_bootstrap_dataset.py --n-per-shot 200
python ../preprocessing/build_dataset.py --input ../datasets/processed/bootstrap_dataset.csv
python train_shot_classifier.py
python train_footwork.py
python train_bat_swing.py
python train_balance.py
```
This writes versioned artifacts into `models/<name>/v1/`, each flagged
`is_demo: true` in its metadata — the UI visibly labels any prediction made
with these models as a demo, not a real assessment. See
`docs/model_training.md` for how to swap in real labeled data later.

## AI Coaching Feedback (Grok)
The player report can show plain-language coaching written by xAI's Grok **from the measurements the Python
pipeline already produced** (it never changes a score). Add `XAI_API_KEY` and `XAI_MODEL` to `backend/.env`,
run `alembic upgrade head`, restart the backend. Details: `docs/llm_feedback.md`.

## Demo Logins (after running `scripts/seed.py`)
| Role  | Email               | Password    |
|-------|---------------------|-------------|
| Player| player1@athlix.demo | Athlix@123  |
| Scout | scout1@athlix.demo  | Athlix@123  |
| Admin | admin@athlix.demo   | Athlix@123  |

## Documentation
- `docs/architecture.md` — system design
- `docs/llm_feedback.md` — Grok AI coaching feedback
- `docs/setup.md` — detailed setup & troubleshooting
- `docs/api.md` — API reference (also live at `/docs`)
- `docs/database.md` — schema
- `docs/ml_pipeline.md` — CV + feature engineering pipeline
- `docs/model_training.md` — training real models from labeled video
- `docs/feature_engineering.md` — feature definitions
- `docs/deployment.md` — production notes
- `docs/troubleshooting.md` — common issues

## Limitations (please read)
- Pose quality depends heavily on camera angle, distance, and lighting.
- Performance scores are model estimates, not professional certification.
- XGBoost predictions are only as good as the training data behind them.
- SHAP explains what the model paid attention to — not a causal claim.
- Pose alone cannot measure bat speed, ball speed, or impact force; all
  "swing"/"footwork" features are documented movement proxies.
- Single-camera analysis has inherent limitations.
- **This system must not be the sole basis for high-stakes player selection.**

## Repository Layout
```
athlix/
├── backend/     FastAPI app, SQLAlchemy models, AI pipeline, tests
├── frontend/    React + Vite + Tailwind SPA
├── ml/          Training/evaluation scripts, dataset tooling
├── models/      Versioned trained model artifacts (model.json + metadata.json)
├── storage/     Local video/thumbnail storage (dev)
├── scripts/     seed.py, download_pose_models.sh
├── docs/        Architecture & operational docs
└── docker-compose.yml
```
