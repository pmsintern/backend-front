from typing import Any, List
from datetime import datetime, date, time, timedelta


from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select

from app import crud, models, schemas
from app.core.config import settings
from app.api import deps
from datetime import datetime, date

router = APIRouter()


@router.get("/", response_model=List[schemas.DerivativeInstrDaily])
def read_derivative_instruments(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    from_date: date = Query(deps.get_current_date()),
    to_date: date = Query(deps.get_current_date() + timedelta(days= 30))
) -> Any:
    """
    Retrieve derivative instrument.
    """
    stmt  = select(models.DerivativeInstrDaily).options(joinedload(models.DerivativeInstrDaily.derivative_option),\
                                                        joinedload(models.DerivativeInstrDaily.derivative_bhav))\
                                                        .filter(models.DerivativeInstrDaily.trade_date >= from_date, \
                                                                   models.DerivativeInstrDaily.trade_date <= to_date)\
                                                        .order_by(models.DerivativeInstrDaily.id).offset(skip).limit(limit)
    derivative_instr = db.scalars(stmt).unique().all()
    return derivative_instr

@router.get("/{id}", response_model=schemas.DerivativeInstrDaily)
def read_derivative_instrument(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get derivative instrument by ID.
    """
    # derivative_instr = crud.derivativeinstrdaily.get(db=db, id=id)
    stmt = select(models.DerivativeInstrDaily).options(joinedload(models.DerivativeInstrDaily.derivative_option),\
                                                        joinedload(models.DerivativeInstrDaily.derivative_bhav)).\
                                                        filter(models.DerivativeInstrDaily.id == id)
    derivative_instr = db.scalars(stmt).unique().first()
    if not derivative_instr:
        raise HTTPException(status_code=404, detail="Entry not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return derivative_instr
