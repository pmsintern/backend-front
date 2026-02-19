from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime, date, time
from fastapi import Body
from enum import Enum


##### Tables Schema #####

##### Chartink Alert #####
# Shared properties
class ChartinkAlrtBase(BaseModel):
    stocks: str
    trigger_prices: str
    triggered_at: str
    alert_name: str

# Properties to receive on creation
class ChartinkAlrtCreate(ChartinkAlrtBase):
    scan_name: str
    scan_url: str
    webhook_url: str

# Properties to receive on update
class ChartinkAlrtUpdate(ChartinkAlrtBase):
    alert_status: str
    error_alert_status: Optional[str] = None
    active: Optional[bool] = True

# Properties shared by models stored in DB
class ChartinkAlrtInDBBase(ChartinkAlrtBase):
    id: int

    class Config:
        orm_mode = True
#---------------------------------------------

##### Message Template #####
# Shared properties
class MessageTemplateBase(BaseModel):
    template_name: str
    template_header: str = 'Deven Choksey | Research'
    template_body: str
    template_footer: str = 'Deven Choksey'

# Properties to receive on creation
class MessageTemplateCreate(MessageTemplateBase):
    pass

# Properties to receive on update
class MessageTemplateUpdate(MessageTemplateBase):
    active: Optional[bool] = True

# Properties shared by models stored in DB
class MessageTemplateInDBBase(MessageTemplateBase):
    id: int

    class Config:
        orm_mode = True
#---------------------------------------------

##### Research Alert #####
# Shared properties
class ResearchAlertBase(BaseModel):
    send_to: str
    api_resp: Optional[str] = None

# Properties to receive on creation
class ResearchAlertCreate(ResearchAlertBase):
    msg_template_id: int

# Properties to receive on update
class ResearchAlertUpdate(ResearchAlertBase):
    active: Optional[bool] = True

# Properties shared by models stored in DB
class ResearchAlertInDBBase(ResearchAlertBase):
    id: int
    msg_template: MessageTemplateInDBBase

    class Config:
        orm_mode = True
#---------------------------------------------




# Properties to return to client
class ChartinkAlrt(ChartinkAlrtInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime
#---------------------------------------------

class MessageTemplate(MessageTemplateInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime
#---------------------------------------------

class ResearchAlert(ResearchAlertInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime




# Properties stored in DB
class ChartinkAlrtInDB(ChartinkAlrtInDBBase):
    pass
#---------------------------------------------

class MessageTemplateInDB(MessageTemplateInDBBase):
    pass
#---------------------------------------------

class ResearchAlertInDB(ResearchAlertInDBBase):
    pass
#---------------------------------------------