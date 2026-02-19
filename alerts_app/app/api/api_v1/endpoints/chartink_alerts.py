from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps
from app.scripts.telegram_api import send_msg
from app.core.config import settings


router = APIRouter()


@router.get("", response_model=List[schemas.ChartinkAlrt])
def read_alerts(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve alerts.
    """
    alerts = crud.chartinkalert.get_multi(db, skip=skip, limit=limit)
    return alerts


@router.post("", response_model=schemas.ChartinkAlrt, include_in_schema=False)
async def create_alert(
    *,
    db: Session = Depends(deps.get_db),
    alert_in: schemas.ChartinkAlrtCreate,
    background_tasks: BackgroundTasks,
) -> Any:
    """
    Create new alert.
    """
    alert_in_data = jsonable_encoder(alert_in)
    # alert = crud.chartinkalert.get_by_kwargs(db, alert_in_data)
    # if alert:
    #     raise HTTPException(
    #         status_code=400,
    #         detail="The alert already exists in the system.",
    #     )
    alert = crud.chartinkalert.create(db=db, obj_in=alert_in)

    chat_ids = ["-1001941770969",]
    alert_stocks = alert_in_data["stocks"]
    alert_prices = alert_in_data["trigger_prices"]
    alert_time = alert_in_data["triggered_at"]
    msg = f"Stocks: {alert_stocks}\nPrices: {alert_prices} Time: {alert_time}."
    background_tasks.add_task(send_msg, token= settings.TELEGRAM_PMS_BOT_TOKEN, group_chat_ids= chat_ids, 
                              msg_text= msg, db=db, alert_obj= alert, query_obj = crud.chartinkalert)
    # test_grp_pms_bot = send_msg(token= settings.TELEGRAM_PMS_BOT_TOKEN, group_chat_ids= chat_ids, msg_text= alert_in_data)

    return alert



@router.get("/{id}", response_model=schemas.ChartinkAlrt)
def read_alert(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get alert by ID.
    """
    alert = crud.chartinkalert.get(db=db, id=id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return alert