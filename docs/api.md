# API Reference

Full interactive docs (generated from Pydantic schemas) are always available
at `GET /docs` (Swagger UI) and `GET /openapi.json` while the backend is
running. This file is a quick index.

Base URL: `/api/v1`

## Auth
- `POST /auth/register` — {name, email, password, role: PLAYER|SCOUT}
- `POST /auth/login` — {email, password} → {access_token, refresh_token}
- `POST /auth/refresh` — {refresh_token}
- `GET /auth/me` — current user (requires `Authorization: Bearer <token>`)
- `POST /auth/logout`

## Players
- `GET|PUT /players/me`, `GET /players/me/dashboard`, `GET /players/me/history`
- `GET /players/{player_id}`, `GET /players/{player_id}/analyses`

## Videos
- `POST /videos/upload` (multipart `file`) → {video_id, analysis_job_id, status}
- `GET /videos`, `GET /videos/{id}`, `DELETE /videos/{id}`

## Analyses
- `POST /analyses/{video_id}/start` — re-run analysis on an existing video
- `GET /analyses/{analysis_id}` / `.../report` — full report contract (see
  `backend/app/services/feedback_service.py`)
- `GET /analyses/{analysis_id}/status` — poll while PROCESSING; accepts either
  an `analysis_job_id` or a final `analysis_id`
- `GET /analyses/{analysis_id}/video` — stream the source video file
- `GET /analyses/{analysis_id}/coaching` — AI coaching feedback state (read-only, never calls the LLM).
  `status`: `NOT_GENERATED | GENERATING | READY | FAILED | UNAVAILABLE`
- `POST /analyses/{analysis_id}/coaching` — generate (owner player / admin). Idempotent; returns the saved
  feedback if it already exists. See `docs/llm_feedback.md`

## Drills
- `GET /drills`, `GET /drills/{id}`, `GET /drills/recommended`, `GET /drills/me/all`
- `POST /drills/{id}/complete` — {progress}

## Scout
- `GET /scout/players` — filters: name, city, role, min_score, max_score, shot_type
- `GET /scout/players/{player_id}`, `GET /scout/filters`
- `GET|POST /scout/shortlist`, `PUT|DELETE /scout/shortlist/{id}`

## Admin (role=ADMIN only)
- `GET /admin/users`, `PUT /admin/users/{id}/disable`
- `GET /admin/jobs`, `GET /admin/jobs/failed`
- `GET /admin/models`, `POST /admin/models/activate`
- `GET /admin/statistics`

## Error format
```json
{ "success": false, "error": { "code": "VIDEO_TOO_LARGE", "message": "..." } }
```
Error codes in use: `VALIDATION_ERROR`, `EMAIL_TAKEN`, `AUTH_ERROR`,
`INVALID_CREDENTIALS`, `ACCOUNT_DISABLED`, `FORBIDDEN`, `NOT_FOUND`,
`VIDEO_INVALID`, `VIDEO_TOO_LARGE`, `VIDEO_TOO_LONG`, `INVALID_VIDEO`,
`ML_MODEL_NOT_AVAILABLE`, `MODEL_FEATURE_SCHEMA_MISMATCH`, `INTERNAL_ERROR`.
