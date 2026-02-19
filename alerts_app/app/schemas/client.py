from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime, date, time
from fastapi import Body


##### Tables Schema #####

##### Client Detail #####
# Shared properties
class ClientDetailBase(BaseModel):
    UCC: str
    applicant_name: str
    applicant_pan: Optional[str] = None
    mobile: Optional[str] = None
    email: Optional[str] = None
    CDSL_client_id: Optional[str] = None
    NSDL_client_id: Optional[str] = None
    branch_name: Optional[str] = None
    client_status: Optional[str] = None

# Properties to receive on creation
class ClientDetailCreate(ClientDetailBase):
    pass

# Properties to receive on update
class ClientDetailUpdate(ClientDetailBase):
    active: Optional[bool] = True

# Properties shared by models stored in DB
class ClientDetailInDBBase(ClientDetailBase):
    id: int

    class Config:
        orm_mode = True
#---------------------------------------------

##### Client Holdings #####
# Shared properties
class ClientHoldingsBase(BaseModel):
    client_id: str
    UCC: str
    isin_code: str
    free_qty: str
    pledge_qty: str
    demat_qty: str
    lockin_qty: str
    remat_qty: str
    total_qty: str
    closing_price: float
    total_val: float

# Properties to receive on creation
class ClientHoldingsCreate(ClientHoldingsBase):
    pass

# Properties to receive on update
class ClientHoldingsUpdate(ClientHoldingsBase):
    active: Optional[bool] = True

# Properties shared by models stored in DB
class ClientHoldingsInDBBase(ClientHoldingsBase):
    id: int

    class Config:
        orm_mode = True
#---------------------------------------------




# Properties to return to client
class ClientDetail(ClientDetailInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime
#---------------------------------------------
class ClientHoldings(ClientHoldingsInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime
#---------------------------------------------




# Properties stored in DB
class ClientDetailInDB(ClientDetailInDBBase):
    pass
#---------------------------------------------
class ClientHoldingsInDB(ClientHoldingsInDBBase):
    pass
#---------------------------------------------