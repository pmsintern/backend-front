from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.BrokerUniqueBrokerage] | schemas.BrokerUniqueBrokerage)
def read_brokeruniquebrokerages(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve brokeruniquebrokerages.
    """
    broker_uniquebrokerages = crud.brokeruniquebrokerage.get_multi(db, skip=skip, limit=limit)
    return broker_uniquebrokerages


@router.post("/", response_model=schemas.BrokerUniqueBrokerage)
def create_brokeruniquebrokerage(
    *,
    db: Session = Depends(deps.get_db),
    brokeruniquebrokerage_in: schemas.BrokerUniqueBrokerageCreate,
) -> Any:
    """
    Create new brokeruniquebrokerage.
    """
    brokeruniquebrokerage_in_data = jsonable_encoder(brokeruniquebrokerage_in)
    broker_uniquebrokerage = crud.brokeruniquebrokerage.get_by_kwargs(db, brokeruniquebrokerage_in_data)
    if broker_uniquebrokerage:
        raise HTTPException(
            status_code=400,
            detail="The broker unique brokerage already exists in the system.",
        )
    broker_uniquebrokerage = crud.brokeruniquebrokerage.create(db=db, obj_in=brokeruniquebrokerage_in)
    return broker_uniquebrokerage


@router.put("/{id}", response_model=schemas.BrokerUniqueBrokerage)
def update_brokeruniquebrokerage(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    brokeruniquebrokerage_in: schemas.BrokerUniqueBrokerageUpdate,
) -> Any:
    """
    Update an brokeruniquebrokerage.
    """
    broker_uniquebrokerage = crud.brokeruniquebrokerage.get(db=db, id=id)
    if not broker_uniquebrokerage:
        raise HTTPException(status_code=404, detail="broker unique brokerage not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    broker_uniquebrokerage = crud.brokeruniquebrokerage.update(db=db, db_obj=broker_uniquebrokerage, obj_in=brokeruniquebrokerage_in)
    return broker_uniquebrokerage


@router.get("/{id}", response_model=schemas.BrokerUniqueBrokerage)
def read_brokeruniquebrokerage(
    *,
    db: Session = Depends(deps.get_db),
    id: int
) -> Any:
    """
    Get brokeruniquebrokerage by ID.
    """
    broker_uniquebrokerage = crud.brokeruniquebrokerage.get(db=db, id=id)
    if not broker_uniquebrokerage:
        raise HTTPException(status_code=404, detail="broker unique brokerage not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return broker_uniquebrokerage


@router.delete("/{id}", response_model=schemas.BrokerUniqueBrokerage)
def delete_brokeruniquebrokerage(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an brokeruniquebrokerage.
    """
    broker_uniquebrokerage = crud.brokeruniquebrokerage.get(db=db, id=id)
    if not broker_uniquebrokerage:
        raise HTTPException(status_code=404, detail="broker unique brokerage not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    broker_uniquebrokerage = crud.brokeruniquebrokerage.remove(db=db, id=id)
    return broker_uniquebrokerage