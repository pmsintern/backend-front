from fastapi import APIRouter

from .mw import portfolio_rev, holding_rep, scheme, valuation_rep, nav_rep

router = APIRouter()
router.include_router(holding_rep.router, prefix="/holding_report", tags=["Holding Report"])
router.include_router(nav_rep.router, prefix="/nav_rep", tags=["NAV Report"])
router.include_router(portfolio_rev.router, prefix="/portfolio_review", tags=["Portfolio Review"])
# router.include_router(scheme.router, prefix="/scheme_list", tags=["Scheme List"])
router.include_router(valuation_rep.router, prefix="/valuation_rep", tags=["Valuation Report"])