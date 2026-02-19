from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from fastapi.encoders import able_encoder
# from apscheduler.schedulers.background import BackgroundScheduler

from app import crud, models, schemas
from app.api import deps
from app.core.config import settings
# from app.scripts.crossholding_api import cross_api_data
# from app.scripts.meonclient_api import meon_api_data
from app.core.cron import background_cron


router = APIRouter()
sched = background_cron()

@router.get("/", response_model=List[schemas.TriggerParameters])
async def read_triggers(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve triggers.
    """
    triggers = crud.triggerparameter.get_multi(db, skip=skip, limit=limit)
    return triggers


@router.post("/", response_model=schemas.TriggerParameters)
async def create_trigger(
    *,
    db: Session = Depends(deps.get_db),
    trigger_in: schemas.TriggerParametersCreate,
) -> Any:
    """
    Create new trigger.
    """
    trigger_in_data = jsonable_encoder(trigger_in)
    trigger = crud.triggerparameter.get_by_kwargs(db, trigger_in_data)
    if trigger:
        raise HTTPException(
            status_code=400,
            detail="The trigger already exists in the system.",
        )
    trigger = crud.triggerparameter.create(db=db, obj_in=trigger_in)
    # sched.add_job(cross_api_data, 'cron', day_of_week= trigger.day_of_week, hour= trigger.hour, \
    #             minute= trigger.minute, id= trigger.job_id, args=[db_session])
    return trigger


@router.put("/{id}", response_model=schemas.TriggerParameters)
async def update_trigger(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    trigger_in: schemas.TriggerParametersUpdate,
) -> Any:
    """
    Update an trigger.
    """
    trigger = crud.triggerparameter.get(db=db, id=id)
    if not trigger:
        raise HTTPException(status_code=404, detail="Trigger not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    trigger = crud.triggerparameter.update(db=db, db_obj=trigger, obj_in=trigger_in)
    sched.reschedule_job(trigger.job_id, trigger= 'cron', day_of_week= trigger.day_of_week, hour= trigger.hour, \
                    minute= trigger.minute)
    return trigger


@router.get("/{id}", response_model=schemas.TriggerParameters)
async def read_trigger(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get trigger by ID.
    """
    trigger = crud.triggerparameter.get(db=db, id=id)
    if not trigger:
        raise HTTPException(status_code=404, detail="Trigger not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return trigger