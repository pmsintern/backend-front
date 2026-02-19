from fastapi import APIRouter

from app.api.api_v1.endpoints import pas, pms, deal_allocation

api_router = APIRouter(prefix="/miles")
api_router.include_router(deal_allocation.router, prefix="/deal_allocation", tags=[])
api_router.include_router(pas.router, prefix="/pas", tags=[])
api_router.include_router(pms.router, prefix="/pms", tags=[])