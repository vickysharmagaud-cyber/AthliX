Alembic is fully wired to `app.db.base.Base.metadata` (see `env.py`), but no
migration has been pre-generated in this repo because that requires a live
MySQL connection to diff against. After you set `DATABASE_URL` in `.env` and
create an empty MySQL database, run:

    cd backend
    alembic revision --autogenerate -m "initial schema"
    alembic upgrade head

This will generate one migration containing all 15 tables (users, players,
scouts, videos, analysis_jobs, analyses, analysis_metrics, analysis_features,
analysis_shap, drills, player_drills, shortlists, model_versions, audit_logs)
from the SQLAlchemy models already defined in app/models/.
