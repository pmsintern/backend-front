from typing import Optional, List
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.models.scheduler import TriggerParameters
from app.schemas.scheduler import  TriggerParametersCreate, TriggerParametersUpdate


class CRUDTriggerParameters(CRUDBase[TriggerParameters, TriggerParametersCreate, TriggerParametersUpdate]):
    pass

triggerparameter = CRUDTriggerParameters(TriggerParameters)