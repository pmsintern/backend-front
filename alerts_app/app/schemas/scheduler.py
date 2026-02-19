from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime, date, time
from fastapi import Body


##### Tables Schema #####

##### Trigger Parameter #####
# Shared properties
class TriggerParametersBase(BaseModel):
    job_id: str
    year: Optional[str] = None
    month: Optional[str] = None
    day_of_week: Optional[str] = None
    day: Optional[str] = None
    hour: Optional[str] = None
    minute: Optional[str] = None
    seconds: Optional[str] = None
    run_date: Optional[str] = None

# Properties to receive on creation
class TriggerParametersCreate(TriggerParametersBase):
    pass

# Properties to receive on update
class TriggerParametersUpdate(TriggerParametersBase):
    active: Optional[bool] = True

# Properties shared by models stored in DB
class TriggerParametersInDBBase(TriggerParametersBase):
    id: int

    class Config:
        orm_mode = True
#---------------------------------------------




# Properties to return to client
class TriggerParameters(TriggerParametersInDBBase):
    active: bool
    created_at: datetime
    updated_at: datetime
#---------------------------------------------




# Properties stored in DB
class TriggerParametersInDB(TriggerParametersInDBBase):
    pass
#---------------------------------------------