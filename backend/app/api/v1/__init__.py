from fastapi import APIRouter

from app.api.v1 import auth, players, videos, analyses, drills, scout, admin

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(players.router)
api_router.include_router(videos.router)
api_router.include_router(analyses.router)
api_router.include_router(drills.router)
api_router.include_router(scout.router)
api_router.include_router(admin.router)
