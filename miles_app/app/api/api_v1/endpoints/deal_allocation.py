from fastapi import APIRouter

from .deal_allocations import category, strategy, custodian, family, client_account, broker, deal, scripisin, brokeruniquebrokerage, \
                                scripisinbrokeruniquebrokerage

router = APIRouter()
router.include_router(broker.router, prefix="/broker", tags=["Broker"])
router.include_router(category.router, prefix="/category", tags=["Category"])
router.include_router(client_account.router, prefix="/client_account", tags=["Client Account"])
router.include_router(custodian.router, prefix="/custodian", tags=["Custodian"])
router.include_router(deal.router, prefix="/deal_report", tags=["Deal Report"])
router.include_router(family.router, prefix="/family", tags=["Family"])
router.include_router(strategy.router, prefix="/strategy", tags=["Strategy"])
router.include_router(scripisin.router, prefix="/scripisin", tags=["Scrip Isin"])
router.include_router(brokeruniquebrokerage.router, prefix="/brokeruniquebrokerage", tags=["Unique Brokerage"])
router.include_router(scripisinbrokeruniquebrokerage.router, prefix="/isin&uniquebrokeragemapping", tags=["Isin and Brokerage Mapping"])