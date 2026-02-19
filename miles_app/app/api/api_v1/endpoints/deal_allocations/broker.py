from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi.encoders import jsonable_encoder

from app import crud, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.Broker] | schemas.Broker)
def read_brokers(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve brokers.
    """
    brokers = crud.broker.get_multi(db, skip=skip, limit=limit)
    return brokers


@router.post("/", response_model=schemas.Broker)
def create_broker(
    *,
    db: Session = Depends(deps.get_db),
    broker_in: schemas.BrokerCreate,
) -> Any:
    """
    Create new broker.
    """
    broker_in_data = jsonable_encoder(broker_in)
    broker = crud.broker.get_by_kwargs(db, broker_in_data)
    if broker:
        raise HTTPException(
            status_code=400,
            detail="The broker already exists in the system.",
        )
    broker = crud.broker.create(db=db, obj_in=broker_in)
    return broker


@router.put("/{id}", response_model=schemas.Broker)
def update_broker(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    broker_in: schemas.BrokerUpdate,
) -> Any:
    """
    Update an broker.
    """
    broker = crud.broker.get(db=db, id=id)
    if not broker:
        raise HTTPException(status_code=404, detail="broker not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    broker = crud.broker.update(db=db, db_obj=broker, obj_in=broker_in)
    return broker


@router.get("/{id}", response_model=schemas.Broker)
def read_broker(
    *,
    db: Session = Depends(deps.get_db),
    id: int
) -> Any:
    """
    Get broker by ID.
    """
    broker = crud.broker.get(db=db, id=id)
    if not broker:
        raise HTTPException(status_code=404, detail="broker not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return broker


@router.delete("/{id}", response_model=schemas.Broker)
def delete_broker(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an broker.
    """
    broker = crud.broker.get(db=db, id=id)
    if not broker:
        raise HTTPException(status_code=404, detail="broker not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    broker = crud.broker.remove(db=db, id=id)
    return broker
@router.delete ("{id}",response_model=schemas.broker)
def delete_broker(
    *,
)