from fastapi import APIRouter

from app.api.api_v1.endpoints import chartink_alerts, research_alerts,clients, schedulers

api_router = APIRouter(prefix="/alerts")
api_router.include_router(chartink_alerts.router, prefix="/chartink", tags=["Chartink"])
api_router.include_router(research_alerts.router, prefix="/research", tags=["Research"])
api_router.include_router(clients.router, prefix="/client", tags=[])
api_router.include_router(schedulers.router, prefix="/schedulers", tags=["Schedulers"])
