from fastapi import APIRouter

from app.api.api_v1.endpoints import strategy


api_router = APIRouter(prefix="/strategy")
api_router.include_router(strategy.router, prefix="/report", tags=["Report"])

