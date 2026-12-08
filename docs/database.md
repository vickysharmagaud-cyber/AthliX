# Database Schema

All tables are defined as SQLAlchemy 2.x typed models under `backend/app/models/`.
Run `alembic upgrade head` to create them; do not create tables by hand.

| Table              | File                          | Notes |
|--------------------|-------------------------------|-------|
| users              | models/user.py                | role: PLAYER/SCOUT/ADMIN, Argon2 password_hash |
| players            | models/player.py              | 1:1 with users where role=PLAYER |
| scouts             | models/scout.py                | 1:1 with users where role=SCOUT |
| videos             | models/video.py                | storage_key only — binary never in MySQL |
| analysis_jobs      | models/analysis.py             | QUEUED/PROCESSING/COMPLETED/FAILED + stage/progress |
| analyses           | models/analysis.py             | final scores, shot, quality, is_demo flag |
| analysis_metrics   | models/analysis.py             | generic metric_name/value/unit rows |
| analysis_features  | models/analysis.py             | full feature vector, grouped + schema-versioned |
| analysis_shap      | models/analysis.py             | per-feature SHAP contributions, ranked |
| drills             | models/drill.py                | drill catalog |
| player_drills      | models/drill.py                | assignment + progress per player |
| shortlists         | models/shortlist.py            | scout_id/player_id unique pair, priority, notes |
| model_versions     | models/model_version.py        | one row per trained artifact, is_demo flag |
| analysis_feedback  | models/analysis_feedback.py    | AI coaching text per analysis (status, JSON, attempts); additive only |
| audit_logs         | models/audit_log.py            | generic action log |

## Relationships
See `docs/architecture.md` diagram and each model's `relationship(...)` calls
for cascade behavior (e.g. deleting a player cascades to their videos/drills).

## Why `analysis_features`/`analysis_shap` are row-per-feature, not JSON blobs
Keeping features and SHAP values as individual rows (rather than one big JSON
column) makes it possible to query/aggregate across analyses later (e.g. "show
me the average stride_length across all of a player's videos") without parsing
JSON in application code.
