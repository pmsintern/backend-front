from fastapi import APIRouter

from app.api.api_v1.endpoints import derivatives, equitys

api_router = APIRouter(prefix="/analytics")
api_router.include_router(derivatives.router, prefix="/derivatives", tags=[])
api_router.include_router(equitys.router, prefix="/equitys", tags=[])