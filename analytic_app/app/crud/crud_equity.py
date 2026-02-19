from app.crud.base import CRUDBase
from app.models.equity import ExgTypeMaster, SeriesTypeMaster, EquitySymDaily, EquityExgAndSer, EquityDailyBhav
from app.schemas.equity import ExgTypMstCreate, ExgTypMstUpdate, SerTypMstCreate, SerTypMstUpdate, EquitySymDailyCreate, EquitySymDailyUpdate,\
                                EquityExgAndSerCreate, EquityExgAndSerUpdate, EquityDailyBhavCreate, EquityDailyBhavUpdate


class CRUDExgTypeMaster(CRUDBase[ExgTypeMaster, ExgTypMstCreate, ExgTypMstUpdate]):
    pass

class CRUDSeriesTypeMaster(CRUDBase[SeriesTypeMaster, SerTypMstCreate, SerTypMstUpdate]):
    pass

class CRUDEquitySymDaily(CRUDBase[EquitySymDaily, EquitySymDailyCreate, EquitySymDailyUpdate]):
    pass

class CRUDEquityExgAndSer(CRUDBase[EquityExgAndSer, EquityExgAndSerCreate, EquityExgAndSerUpdate]):
    pass

class CRUDEquityDailyBhav(CRUDBase[EquityDailyBhav, EquityDailyBhavCreate, EquityDailyBhavUpdate]):
    pass

exgtypemaster = CRUDExgTypeMaster(ExgTypeMaster)
seriestypemaster = CRUDSeriesTypeMaster(SeriesTypeMaster)
equitysymdaily = CRUDEquitySymDaily(EquitySymDaily)
equityexgandser = CRUDEquityExgAndSer(EquityExgAndSer)
equitydailybhav = CRUDEquityDailyBhav(EquityDailyBhav)