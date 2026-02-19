from fastapi import APIRouter

from app.api.api_v1.endpoints.equity import exchange_type, series_type, equity_sym, equity_bhav

router = APIRouter()
router.include_router(exchange_type.router, prefix="/exchange_type", tags=["Exchange type Master"])
router.include_router(series_type.router, prefix="/series_type", tags=["Series type Master"])
router.include_router(equity_sym.router, prefix="/equity_sym", tags=["Equity Symbol"])
router.include_router(equity_bhav.router, prefix="/equity_bhav", tags=["Equity Daily Bhav"])