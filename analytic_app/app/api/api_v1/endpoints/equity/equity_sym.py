from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.EquitySymDaily])
def read_equity_symbols(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve equity symbol.
    """
    stmt  = select(models.EquitySymDaily).options(joinedload(models.EquitySymDaily.equity_exchange),\
                                                        joinedload(models.EquitySymDaily.equity_bhav))\
                                                        .order_by(models.EquitySymDaily.id).offset(skip).limit(limit)
    equity_sym = db.scalars(stmt).unique().all()
    return equity_sym

@router.get("/{id}", response_model=schemas.EquitySymDaily)
def read_equity_symbol(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get equity symbol by ID.
    """
    # equity_instr = crud.equityinstrdaily.get(db=db, id=id)
    stmt = select(models.EquitySymDaily).options(joinedload(models.EquitySymDaily.equity_exchange),\
                                                        joinedload(models.EquitySymDaily.equity_bhav)).\
                                                        filter(models.EquitySymDaily.id == id)
    equity_sym = db.scalars(stmt).unique().first()
    if not equity_sym:
        raise HTTPException(status_code=404, detail="Entry not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return equity_sym
