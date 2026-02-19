from fastapi import APIRouter

from .client import client_details, client_holdings

router = APIRouter()
router.include_router(client_details.router, prefix="/details", tags=["Client Details"])
router.include_router(client_holdings.router, prefix="/holdings", tags=["Client Holdings"])
