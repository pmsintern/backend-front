from fastapi import APIRouter

from . import symbol_type
from app.api.api_v1.endpoints.derivative import instrument_type, option_type, derivative_instr, derivative_bhav

router = APIRouter()
router.include_router(symbol_type.router, prefix="/symbol_type", tags=["Symbol type Master"])
router.include_router(instrument_type.router, prefix="/instrument_type", tags=["Instrument type Master"])
router.include_router(option_type.router, prefix="/option_type", tags=["Option type Master"])
router.include_router(derivative_instr.router, prefix="/derivative_instr", tags=["Derivative Instrument"])
router.include_router(derivative_bhav.router, prefix="/derivative_bhav", tags=["Derivative Daily Bhav"])