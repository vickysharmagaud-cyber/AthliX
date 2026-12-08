"""
Application-level exceptions and their FastAPI handlers.
Guarantees the response contract from spec section 67:
{ "success": false, "error": { "code": "...", "message": "..." } }
Stack traces are logged server-side only, never returned to clients.
"""
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import logger


class AthliXError(Exception):
    """Base application error carrying a machine-readable error code."""

    code: str = "APPLICATION_ERROR"
    status_code: int = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str, code: str | None = None, status_code: int | None = None):
        self.message = message
        if code:
            self.code = code
        if status_code:
            self.status_code = status_code
        super().__init__(message)


class NotFoundError(AthliXError):
    code = "NOT_FOUND"
    status_code = status.HTTP_404_NOT_FOUND


class ValidationError(AthliXError):
    code = "VALIDATION_ERROR"
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY


class AuthError(AthliXError):
    code = "AUTH_ERROR"
    status_code = status.HTTP_401_UNAUTHORIZED


class ForbiddenError(AthliXError):
    code = "FORBIDDEN"
    status_code = status.HTTP_403_FORBIDDEN


class VideoError(AthliXError):
    code = "VIDEO_INVALID"
    status_code = status.HTTP_400_BAD_REQUEST


class ModelUnavailableError(AthliXError):
    code = "ML_MODEL_NOT_AVAILABLE"
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE


class SchemaMismatchError(AthliXError):
    code = "MODEL_FEATURE_SCHEMA_MISMATCH"
    status_code = status.HTTP_409_CONFLICT


def _error_response(code: str, message: str, status_code: int) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"success": False, "error": {"code": code, "message": message}},
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AthliXError)
    async def athlix_error_handler(request: Request, exc: AthliXError):
        logger.warning(f"AthliXError code={exc.code} path={request.url.path} msg={exc.message}")
        return _error_response(exc.code, exc.message, exc.status_code)

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        return _error_response("HTTP_ERROR", str(exc.detail), exc.status_code)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception(f"Unhandled exception on {request.url.path}: {exc}")
        return _error_response("INTERNAL_ERROR", "An unexpected error occurred.", 500)
