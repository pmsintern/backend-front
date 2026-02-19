from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps


router = APIRouter()


@router.get("", response_model=List[schemas.ClientHoldings])
def read_holdings(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve client holdings.
    """
    client_holdings = crud.clientholdings.get_multi(db, skip=skip, limit=limit)
    return client_holdings


@router.post("", response_model=schemas.ClientHoldings)
async def create_holding(
    *,
    db: Session = Depends(deps.get_db),
    client_holding_in: schemas.ClientHoldingsCreate,
) -> Any:
    """
    Create new client holding.
    """
    client_holding_in_data = jsonable_encoder(client_holding_in)
    client_holding = crud.clientholdings.get_by_kwargs(db, client_holding_in_data)
    if client_holding:
        raise HTTPException(
            status_code=400,
            detail="The client holding already exists in the system.",
        )
    client_holding = crud.clientholdings.create(db=db, obj_in=client_holding_in)
    return client_holding


@router.get("/{id}", response_model=schemas.ClientHoldings)
def read_holding(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get client holding by ID.
    """
    client_holding = crud.clientholdings.get(db=db, id=id)
    if not client_holding:
        raise HTTPException(status_code=404, detail="Client holding not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return client_holding