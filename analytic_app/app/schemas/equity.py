from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime, date, time
from fastapi import Body
from .derivative import SymTypMstInDBBase


##### Equity Tables Schema #####

##### Equity Master Tables Schema #####
class ExgTypMstBase(BaseModel):
    exchange_type: str

class ExgTypMstCreate(ExgTypMstBase):
    pass

class ExgTypMstUpdate(ExgTypMstBase):
    active: Optional[bool] = True

class ExgTypMstInDBBase(ExgTypMstBase):
    id: int

    class Config:
        orm_mode = True

#---------------------------------------------

class SerTypMstBase(BaseModel):
    series_type: str

class SerTypMstCreate(SerTypMstBase):
    pass

class SerTypMstUpdate(SerTypMstBase):
    active: Optional[bool] = True

class SerTypMstInDBBase(SerTypMstBase):
    id: int

    class Config:
        orm_mode = True

#---------------------------------------------

##### Equity Functional Tables Schema #####
class EquityDailyBhavBase(BaseModel):
    trade_time: time = Body(default=datetime.now().strftime("%H:%M:%S"))
    open_pr: float
    high_pr: float
    low_pr: float
    close_pr: float
    last_pr: float
    prev_close_pr: float
    ttl_trd_qty: int
    ttl_trd_val: float
    ttl_trades: int

class EquityDailyBhavCreate(EquityDailyBhavBase):
    symbol_type: str
    trade_date: datetime = Body(default=datetime.now())
    exchange_type: str
    series_type: str

class EquityDailyBhavUpdate(EquityDailyBhavBase):
    active: Optional[bool] = True

class EquityDailyBhavInDBBase(EquityDailyBhavBase):
    id: int

    class Config:
        orm_mode = True

#---------------------------------------------

class EquityExgAndSerBase(BaseModel):
    pass

class EquityExgAndSerCreate(EquityExgAndSerBase):
    pass

class EquityExgAndSerUpdate(EquityExgAndSerBase):
    active: Optional[bool] = True

class EquityExgAndSerInDBBase(EquityExgAndSerBase):
    id: int
    exchange: ExgTypMstInDBBase
    series: SerTypMstInDBBase

    class Config:
        orm_mode = True

#---------------------------------------------

class EquitySymDailyBase(BaseModel):
    trade_date: datetime = Body(default=datetime.now())

class EquitySymDailyCreate(EquitySymDailyBase):
    symbol_type_id: int

class EquitySymDailyUpdate(EquitySymDailyBase):
    active: Optional[bool] = True

class EquitySymDailyInDBBase(EquitySymDailyBase):
    id: int
    symbol: SymTypMstInDBBase

    class Config:
        orm_mode = True

#---------------------------------------------


# Properties to return to client
class ExgTypMst(ExgTypMstInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime

class SerTypMst(SerTypMstInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime

class EquityDailyBhav(EquityDailyBhavInDBBase):
    equity_symbol: EquitySymDailyInDBBase
    equity_exchange: Optional[EquityExgAndSerInDBBase]
    active: bool
    created_at: datetime
    updated_at: datetime

class EquityExgAndSer(EquityExgAndSerInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime

class EquitySymDaily(EquitySymDailyInDBBase):
    equity_exchange: List[EquityExgAndSerInDBBase]
    equity_bhav: List[EquityDailyBhavInDBBase]
    active: bool
    created_at: datetime
    updated_at: datetime
#---------------------------------------------


# Properties to stored in DB
class ExgTypMstInDB(ExgTypMstInDBBase):
    pass

class SerTypMstInDB(SerTypMstInDBBase):
    pass

class EquityDailyBhavInDB(EquityDailyBhavInDBBase):
    pass

class EquityExgAndSerInDB(EquityExgAndSerInDBBase):
    pass

class EquitySymDailyInDB(EquitySymDailyInDBBase):
    pass