from fastapi import APIRouter

from .mpms import portfolio_rev, holding_rep, scheme, valuation_rep, nav_rep, perf_summary_rep, brokerage, finance_rep, \
                  divd_summary_rep, corpus_reg

router = APIRouter()
router.include_router(brokerage.router, prefix="/broker_summary_rep", tags=["Brokerage"])
router.include_router(corpus_reg.router, prefix="/corpus", tags=["Corpus"])
router.include_router(divd_summary_rep.router, prefix="/divd_summary_rep", tags=["Dividend Summary Report"])
router.include_router(finance_rep.router, prefix="/financial_statement", tags=["Financial Statement"])
router.include_router(holding_rep.router, prefix="/holding_report", tags=["Holding Report"])
router.include_router(nav_rep.router, prefix="/nav_rep", tags=["NAV Report"])
router.include_router(perf_summary_rep.router, prefix="/perf_summary_rep", tags=["Perfomance Summary Report"])
router.include_router(portfolio_rev.router, prefix="/portfolio_review", tags=["Portfolio Review"])
# router.include_router(scheme.router, prefix="/scheme_list", tags=["Scheme List"])
router.include_router(valuation_rep.router, prefix="/valuation_rep", tags=["Valuation Report"])