from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.ScripIsinBrokerUniqueBrokerage] | schemas.ScripIsinBrokerUniqueBrokerage)
def read_scripisinbrokeruniquebrokerages(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve scripisin and brokeruniquebrokerage mappings.
    """
    scripisin_brokeruniquebrokerages = crud.scripisinbrokeruniquebrokerage.get_multi(db, skip=skip, limit=limit)
    return scripisin_brokeruniquebrokerages


@router.post("/", response_model=schemas.ScripIsinBrokerUniqueBrokerage)
def create_scripisinbrokeruniquebrokerage(
    *,
    db: Session = Depends(deps.get_db),
    scripisinbrokeruniquebrokerage_in: schemas.ScripIsinBrokerUniqueBrokerageCreate,
) -> Any:
    """
    Create new scripisin and brokeruniquebrokerage mapping.
    """
    scripisinbrokeruniquebrokerage_in_data = jsonable_encoder(scripisinbrokeruniquebrokerage_in)
    scripisin_brokeruniquebrokerage = crud.scripisinbrokeruniquebrokerage.get_by_kwargs(db, scripisinbrokeruniquebrokerage_in_data)
    if scripisin_brokeruniquebrokerage:
        raise HTTPException(
            status_code=400,
            detail="The isin and unique brokerage mapping already exists in the system.",
        )
    scripisin_brokeruniquebrokerage = crud.scripisinbrokeruniquebrokerage.create(db=db, obj_in=scripisinbrokeruniquebrokerage_in)
    return scripisin_brokeruniquebrokerage


@router.put("/{id}", response_model=schemas.ScripIsinBrokerUniqueBrokerage)
def update_scripisinbrokeruniquebrokerage(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    scripisinbrokeruniquebrokerage_in: schemas.ScripIsinBrokerUniqueBrokerageUpdate,
) -> Any:
    """
    Update an scripisin and brokeruniquebrokerage mapping.
    """
    scripisin_brokeruniquebrokerage = crud.scripisinbrokeruniquebrokerage.get(db=db, id=id)
    if not scripisin_brokeruniquebrokerage:
        raise HTTPException(status_code=404, detail="isin and unique brokerage mapping not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    scripisin_brokeruniquebrokerage = crud.scripisinbrokeruniquebrokerage.update(db=db, db_obj=scripisin_brokeruniquebrokerage, obj_in=scripisinbrokeruniquebrokerage_in)
    return scripisin_brokeruniquebrokerage


@router.get("/{id}", response_model=schemas.ScripIsinBrokerUniqueBrokerage)
def read_scripisinbrokeruniquebrokerage(
    *,
    db: Session = Depends(deps.get_db),
    id: int
) -> Any:
    """
    Get scripisin and brokeruniquebrokerage mapping by ID.
    """
    scripisin_brokeruniquebrokerage = crud.scripisinbrokeruniquebrokerage.get(db=db, id=id)
    if not scripisin_brokeruniquebrokerage:
        raise HTTPException(status_code=404, detail="isin and unique brokerage mapping not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return scripisin_brokeruniquebrokerage


@router.delete("/{id}", response_model=schemas.ScripIsinBrokerUniqueBrokerage)
def delete_scripisinbrokeruniquebrokerage(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an scripisin and brokeruniquebrokerage mapping.
    """
    scripisin_brokeruniquebrokerage = crud.scripisinbrokeruniquebrokerage.get(db=db, id=id)
    if not scripisin_brokeruniquebrokerage:
        raise HTTPException(status_code=404, detail="isin and unique brokerage mapping not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    scripisin_brokeruniquebrokerage = crud.scripisinbrokeruniquebrokerage.remove(db=db, id=id)
    return scripisin_brokeruniquebrokerage