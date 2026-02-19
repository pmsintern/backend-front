from app.crud.base import CRUDBase
from app.models.deal_allocation import Category, Strategy, Custodian, Family, ClientAccount, Broker, DealFile, TradeFile, ScripIsin, \
                                        BrokerUniqueBrokerage, ScripIsinBrokerUniqueBrokerage
from app.schemas.deal_allocation import CategoryCreate, CategoryUpdate, StrategyCreate, StrategyUpdate, CustodianCreate, CustodianUpdate, \
                                        FamilyCreate, FamilyUpdate, ClientAccountCreate, ClientAccountUpdate, BrokerCreate, BrokerUpdate, \
                                        DealFileCreate, DealFileUpdate, TradeFileCreate, TradeFileUpdate, \
                                        ScripIsinCreate, ScripIsinUpdate, BrokerUniqueBrokerageCreate, BrokerUniqueBrokerageUpdate, \
                                        ScripIsinBrokerUniqueBrokerageCreate, ScripIsinBrokerUniqueBrokerageUpdate


class CRUDCategory(CRUDBase[Category, CategoryCreate, CategoryUpdate]):
    pass

class CRUDStrategy(CRUDBase[Strategy, StrategyCreate, StrategyUpdate]):
    pass

class CRUDCustodian(CRUDBase[Custodian, CustodianCreate, CustodianUpdate]):
    pass

class CRUDFamily(CRUDBase[Family, FamilyCreate, FamilyUpdate]):
    pass

class CRUDClientAccount(CRUDBase[ClientAccount, ClientAccountCreate, ClientAccountUpdate]):
    pass

class CRUDBroker(CRUDBase[Broker, BrokerCreate, BrokerUpdate]):
    pass

class CRUDDealFile(CRUDBase[DealFile, DealFileCreate, DealFileUpdate]):
    pass

class CRUDTradeFile(CRUDBase[TradeFile, TradeFileCreate, TradeFileUpdate]):
    pass

class CRUDScripIsin(CRUDBase[ScripIsin, ScripIsinCreate, ScripIsinUpdate]):
    pass

class CRUDBrokerUniqueBrokerage(CRUDBase[BrokerUniqueBrokerage, BrokerUniqueBrokerageCreate, BrokerUniqueBrokerageUpdate]):
    pass

class CRUDScripIsinBrokerUniqueBrokerage(CRUDBase[ScripIsinBrokerUniqueBrokerage, ScripIsinBrokerUniqueBrokerageCreate, ScripIsinBrokerUniqueBrokerageUpdate]):
    pass

category = CRUDCategory(Category)
strategy = CRUDStrategy(Strategy)
custodian = CRUDCustodian(Custodian)
family = CRUDFamily(Family)
client_account = CRUDClientAccount(ClientAccount)
broker = CRUDBroker(Broker)
deal_file = CRUDDealFile(DealFile)
trade_file = CRUDTradeFile(TradeFile)
scripisin = CRUDScripIsin(ScripIsin)
brokeruniquebrokerage = CRUDBrokerUniqueBrokerage(BrokerUniqueBrokerage)
scripisinbrokeruniquebrokerage = CRUDScripIsinBrokerUniqueBrokerage(ScripIsinBrokerUniqueBrokerage)