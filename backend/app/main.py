"""
AthliX FastAPI application entrypoint.
Loads ML models once at startup (section 36), never during a request.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import logger
from app.api.v1 import api_router
from app.ai.models.manager import model_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME} ({settings.ENVIRONMENT})")
    model_manager.load_all()
    yield
    logger.info("Shutting down AthliX API")


app = FastAPI(
    title="AthliX API",
    description="AI-powered cricket batting analysis and scouting platform.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def root():
    return {"success": True, "message": f"{settings.APP_NAME} API is running.", "docs": "/docs"}


@app.get("/health")
def health():
    return {
        "success": True,
        "status": "ok",
        "models_loaded": {
            name: model_manager.is_available(name)
            for name in ["shot_classifier", "footwork", "bat_swing", "balance"]
        },
    }
