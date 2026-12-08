# AI Coaching Feedback (Grok / xAI)

The Python analysis pipeline stays **authoritative**: it produces every number (scores, shot label, confidence,
SHAP). Grok only *explains* those results in plain language. It cannot change a score or a shot label, and
anything it writes that is not backed by the measurements is dropped before the player sees it.

## Data flow

```
completed analysis (MySQL)                      React report page
   scores / features / SHAP / rule findings          │  GET  /api/v1/analyses/{id}/coaching   (read only)
            │                                        │  POST /api/v1/analyses/{id}/coaching   (owner/admin)
            ▼                                        ▼
  evidence.py  ──►  compact evidence payload  ──►  CoachingEngine ──► Grok Responses API (backend only)
  (no names, no video, no free text)                   │                 POST https://api.x.ai/v1/responses
                                                       ▼
                                      validator.py  (schema + evidence grounding)
                                                       ▼
                                      analysis_feedback table (cached; one row per analysis)
```

* xAI API verified against the official docs on 2026-10-09: base URL `https://api.x.ai/v1`, **Responses API**
  (`/v1/responses`; Chat Completions is marked legacy), strict JSON-schema structured outputs, `store: false`
  so xAI does not retain the conversation. Model id is **configuration**, not code (`XAI_MODEL`).
* The key is read only in `app/services/llm_feedback_service.py` from `backend/.env`, held as a pydantic
  `SecretStr`, sent only in the `Authorization` header, and masked in every log/error string.

## Setup

1. Add to **your own** `backend/.env` (never commit it; `.env` is git-ignored):
   ```
   XAI_API_KEY=your_real_key_from_console.x.ai
   XAI_MODEL=grok-4.7
   ```
   Optional tuning variables are listed in `backend/.env.example`. Leave `XAI_API_KEY` empty to switch the
   feature off — the report then shows "AI coaching feedback is not enabled" and everything else works.
2. `cd backend && alembic upgrade head` — creates one new table, `analysis_feedback` (no existing table is touched).
3. Restart the backend (settings are read at startup): `uvicorn app.main:app --reload`.
4. Frontend needs no new settings or packages.

| Variable | Default | Meaning |
|---|---|---|
| `XAI_API_KEY` | _(empty)_ | Secret key. Empty = feature disabled |
| `XAI_MODEL` | _(empty)_ | Model id from https://docs.x.ai/developers/models (no hardcoded default in code) |
| `LLM_FEEDBACK_ENABLED` | `true` | Master switch |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | Must be `https` (localhost excepted) |
| `XAI_TIMEOUT_SECONDS` | `90` | Per request |
| `XAI_MAX_RETRIES` | `1` | Retries for timeouts / 429 / 5xx |
| `XAI_MAX_OUTPUT_TOKENS` | `6000` | Reasoning tokens count toward this |
| `XAI_RESPONSE_FORMAT` | `json_schema` | `json_schema` \| `json_object` \| `none` (auto-falls back once if rejected) |
| `XAI_TEMPERATURE` | _(unset)_ | Only sent when set |
| `XAI_RETRY_COOLDOWN_SECONDS` | `10` | Minimum gap between failed attempts |
| `XAI_MAX_ATTEMPTS_PER_ANALYSIS` | `5` | Spend cap per analysis |

## Anti-hallucination rules (all enforced in code, not just in the prompt)

| Rule | Where |
|---|---|
| Only measured values reach the model; missing/NaN values are listed as *unavailable* | `evidence.py` |
| User-entered profile text is whitelisted (batting hand / role only) — prompt-injection safe | `evidence.py` |
| Model must cite evidence keys; the schema `enum`s are the real keys for *this* analysis | `prompt.py` |
| Unknown or unavailable metric referenced ⇒ that point is dropped | `validator.py` |
| Numbers not present in the data (e.g. "142°") ⇒ point dropped | `validator.py` |
| Bat / ball / speed / impact-force claims ⇒ point dropped (these are not measured) | `validator.py` |
| Strengths need a score ≥ 65 or a feature that *raised* a prediction; improvements need a score < 80 or a feature that *lowered* one; drills must target such a need | `validator.py` |
| Low-confidence / missing shot ⇒ no shot name is ever shown; deterministic "uncertain" text is used | `validator.py` |
| Malformed JSON / wrong types ⇒ rejected (`LLM_BAD_RESPONSE`); nothing survives ⇒ `LLM_EMPTY_RESPONSE` | `validator.py` |
| No usable scores ⇒ **no LLM call**; an honest limitation is stored instead | `coaching_engine.py` |
| Limitations (single camera, estimates, demo model, low pose quality, missing scores) are server-generated | `evidence.py` |
| Links / HTML / control characters are stripped from model text; React renders it as plain text | `validator.py` |

## Reliability and cost control

* One successful generation per analysis; it is cached in `analysis_feedback` and reused.
* An atomic claim (`GENERATING`) stops double clicks / React StrictMode from making two paid calls; a stuck
  claim is reclaimed after `timeout × (retries+1) + 30 s`.
* Failures are stored as `FAILED` with a safe message, retry is allowed after the cooldown, capped by
  `XAI_MAX_ATTEMPTS_PER_ANALYSIS`.
* Generation is owner-player/admin only. Any signed-in user can *read* saved feedback (same as `/report`).

## Error codes (`error.code` in the coaching response)

`LLM_NOT_CONFIGURED`, `LLM_AUTH_FAILED`, `LLM_MODEL_NOT_FOUND`, `LLM_BAD_REQUEST`, `LLM_RATE_LIMITED`,
`LLM_TIMEOUT`, `LLM_UNAVAILABLE`, `LLM_BAD_RESPONSE`, `LLM_EMPTY_RESPONSE`, `LLM_REFUSED`,
`LLM_ATTEMPTS_EXHAUSTED`, `LLM_INTERNAL_ERROR`. Users only ever see the generic message; the technical detail
is in `backend/logs/athlix.log` (secrets masked).

## Tests (no real key, no paid calls)

```
cd backend
pytest tests -k "llm or grok or coaching"
```
`test_llm_evidence_validator.py`, `test_grok_client.py` and `test_coaching_engine.py` are pure Python (mocked
transport / client). `test_llm_feedback_db.py` and `test_coaching_api.py` need the full backend dependencies and
exercise SQLite + the HTTP endpoints.

## Known limitations

* The grounding checks verify *what a point cites and which numbers/claims it makes*; they cannot prove that a
  free-text sentence is semantically perfect. Treat the text as AI-generated guidance.
* Measurements have no coach-validated "good" ranges, so feedback is anchored on score bands and SHAP direction.
* Provider model ids change over time; update `XAI_MODEL` if xAI retires one.
