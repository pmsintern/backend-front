from app.crud.base import CRUDBase
from app.models.derivative import SymTypeMaster, InstrTypeMaster, OptTypeMaster, DerivativeInstrDaily, DerivativeOpt, DerivativeDailyBhav
from app.schemas.derivative import SymTypMstCreate, SymTypMstUpdate, InstrTypMstCreate, InstrTypMstUpdate, OptTypMstCreate, OptTypMstUpdate,\
                                    DerivativeInstrDailyCreate, DerivativeInstrDailyUpdate, DerivativeOptCreate, DerivativeOptUpdate,\
                                    DerivativeDailyBhavCreate, DerivativeDailyBhavUpdate


class CRUDSymTypeMaster(CRUDBase[SymTypeMaster, SymTypMstCreate, SymTypMstUpdate]):
    pass

class CRUDInstrTypeMaster(CRUDBase[InstrTypeMaster, InstrTypMstCreate, InstrTypMstUpdate]):
    pass

class CRUDOptTypeMaster(CRUDBase[OptTypeMaster, OptTypMstCreate, OptTypMstUpdate]):
    pass

class CRUDDerivativeInstrDaily(CRUDBase[DerivativeInstrDaily, DerivativeInstrDailyCreate, DerivativeInstrDailyUpdate]):
    pass

class CRUDDerivativeOpt(CRUDBase[DerivativeOpt, DerivativeOptCreate, DerivativeOptUpdate]):
    pass

class CRUDDerivativeDailyBhav(CRUDBase[DerivativeDailyBhav, DerivativeDailyBhavCreate, DerivativeDailyBhavUpdate]):
    pass

symtypemaster = CRUDSymTypeMaster(SymTypeMaster)
instrtypemaster = CRUDInstrTypeMaster(InstrTypeMaster)
opttypemaster = CRUDOptTypeMaster(OptTypeMaster)
derivativeinstrdaily = CRUDDerivativeInstrDaily(DerivativeInstrDaily)
derivativeopt = CRUDDerivativeOpt(DerivativeOpt)
derivativedailybhav = CRUDDerivativeDailyBhav(DerivativeDailyBhav)