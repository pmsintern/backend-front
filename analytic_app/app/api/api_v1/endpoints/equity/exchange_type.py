from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.ExgTypMst])
def read_exchange_types(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve exchange type.
    """
    exchange_type = crud.exgtypemaster.get_multi(db, skip=skip, limit=limit)
    return exchange_type


@router.post("/", response_model=schemas.ExgTypMst)
def create_exchange_type(
    *,
    db: Session = Depends(deps.get_db),
    exchange_in: schemas.ExgTypMstCreate,
) -> Any:
    """
    Create new exchange type.
    """
    exchange_in_data = jsonable_encoder(exchange_in)
    exchange_type = crud.exgtypemaster.get_by_kwargs(db, exchange_in_data)
    if exchange_type:
        raise HTTPException(
            status_code=400,
            detail="The exchange type with this exchange already exists in the system.",
        )
    exchange_type = crud.exgtypemaster.create(db=db, obj_in=exchange_in)
    return exchange_type


@router.put("/{id}", response_model=schemas.ExgTypMst)
def update_exchange_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    exchange_in: schemas.ExgTypMstUpdate,
) -> Any:
    """
    Update an exchange type.
    """
    exchange_type = crud.exgtypemaster.get(db=db, id=id)
    if not exchange_type:
        raise HTTPException(status_code=404, detail="exchange type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    exchange_type = crud.exgtypemaster.update(db=db, db_obj=exchange_type, obj_in=exchange_in)
    return exchange_type


@router.get("/{id}", response_model=schemas.ExgTypMst)
def read_exchange_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get exchange type by ID.
    """
    exchange_type = crud.exgtypemaster.get(db=db, id=id)
    if not exchange_type:
        raise HTTPException(status_code=404, detail="exchange type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return exchange_type


@router.delete("/{id}", response_model=schemas.ExgTypMst)
def delete_exchange_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an exchange type.
    """
    exchange_type = crud.exgtypemaster.get(db=db, id=id)
    if not exchange_type:
        raise HTTPException(status_code=404, detail="exchange type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    exchange_type = crud.exgtypemaster.remove(db=db, id=id)
    return exchange_type