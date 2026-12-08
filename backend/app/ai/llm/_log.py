"""Project logger with a stdlib fallback (keeps this package importable in minimal test envs)."""
try:  # the project's loguru logger (configured in app/core/logging.py)
    from app.core.logging import logger  # noqa: F401
except Exception:  # pragma: no cover - only when loguru/config deps are absent
    import logging

    logger = logging.getLogger("athlix.llm")
