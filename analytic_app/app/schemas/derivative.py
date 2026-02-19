from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime, date, time
from fastapi import Body


##### Comman Master Tables Schema #####
# Shared properties
class SymTypMstBase(BaseModel):
    symbol_type: str
    isin: str
    
# Properties to receive on Symbol creation
class SymTypMstCreate(SymTypMstBase):
    pass

# Properties to receive on Symbol update
class SymTypMstUpdate(SymTypMstBase):
    active: Optional[bool] = True

# Properties shared by models stored in DB
class SymTypMstInDBBase(SymTypMstBase):
    id: int

    class Config:
        orm_mode = True
#---------------------------------------------


##### Derivatives Tables Schema #####

##### Derivatives Master Tables Schema #####
class InstrTypMstBase(BaseModel):
    instrument_type: str

class InstrTypMstCreate(InstrTypMstBase):
    pass

class InstrTypMstUpdate(InstrTypMstBase):
    active: Optional[bool] = True

class InstrTypMstInDBBase(InstrTypMstBase):
    id: int

    class Config:
        orm_mode = True
#---------------------------------------------

class OptTypMstBase(BaseModel):
    option_type: str

class OptTypMstCreate(OptTypMstBase):
    pass

class OptTypMstUpdate(OptTypMstBase):
    active: Optional[bool] = True

class OptTypMstInDBBase(OptTypMstBase):
    id: int

    class Config:
        orm_mode = True
#---------------------------------------------


##### Derivatives Functional Tables Schema #####
class DerivativeDailyBhavBase(BaseModel):
    trade_time: time = Body(default=datetime.now().strftime("%H:%M:%S"))
    lot_size: int
    intial_margin: float
    exposure_margin: float
    total_margin: float
    margin_pct: float
    open_pr: float
    high_pr: float
    low_pr: float
    close_pr: float
    settle_pr: float
    contracts: float
    val_in_lakh: float
    open_int: float
    chg_in_oi: float

class DerivativeDailyBhavCreate(DerivativeDailyBhavBase):
    instrument_type: str
    symbol_type: str
    expiry_date: datetime = Body(default=datetime.now())
    trade_date: datetime = Body(default=datetime.now())
    strike_price: Optional[float] = None
    option_type: Optional[str] = None

class DerivativeDailyBhavUpdate(DerivativeDailyBhavBase):
    active: Optional[bool] = True

class DerivativeDailyBhavInDBBase(DerivativeDailyBhavBase):
    id: int

    class Config:
        orm_mode = True
#---------------------------------------------

class DerivativeOptBase(BaseModel):
    strike_price: str

class DerivativeOptCreate(DerivativeOptBase):
    option_type_id: int

class DerivativeOptUpdate(DerivativeOptBase):
    active: Optional[bool] = True

class DerivativeOptInDBBase(DerivativeOptBase):
    id: int
    option: OptTypMstInDBBase

    class Config:
        orm_mode = True
#---------------------------------------------

class DerivativeInstrDailyBase(BaseModel):
    expiry_date: datetime = Body(default=datetime.now())
    trade_date: datetime = Body(default=datetime.now())

class DerivativeInstrDailyCreate(DerivativeInstrDailyBase):
    instrument_type_id: int
    symbol_type_id: int

class DerivativeInstrDailyUpdate(DerivativeInstrDailyBase):
    active: Optional[bool] = True

class DerivativeInstrDailyInDBBase(DerivativeInstrDailyBase):
    id: int
    instrument: InstrTypMstInDBBase
    symbol: SymTypMstInDBBase

    class Config:
        orm_mode = True
#---------------------------------------------


# Properties to return to client
class SymTypMst(SymTypMstInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime

class InstrTypMst(InstrTypMstInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime

class OptTypMst(OptTypMstInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime

class DerivativeDailyBhav(DerivativeDailyBhavInDBBase):
    derivative_instrument: DerivativeInstrDailyInDBBase
    derivative_option: Optional[DerivativeOptInDBBase]
    active: bool
    created_at: datetime
    updated_at: datetime

class DerivativeOpt(DerivativeOptInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime

class DerivativeInstrDaily(DerivativeInstrDailyInDBBase):
    derivative_option: List[DerivativeOptInDBBase]
    derivative_bhav: List[DerivativeDailyBhavInDBBase]
    active: bool
    created_at: datetime
    updated_at: datetime
#---------------------------------------------


# Properties stored in DB
class SymTypMstInDB(SymTypMstInDBBase):
    pass

class InstrTypMstInDB(InstrTypMstInDBBase):
    pass

class OptTypMstInDB(OptTypMstInDBBase):
    pass

class DerivativeDailyBhavInDB(DerivativeDailyBhavInDBBase):
    pass

class DerivativeOptInDB(DerivativeOptInDBBase):
    pass

class DerivativeInstrDailyInDB(DerivativeInstrDailyInDBBase):
    pass

