from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.ScripIsin] | schemas.ScripIsin)
def read_scripisins(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve scripisins.
    """
    scrip_isins = crud.scripisin.get_multi(db, skip=skip, limit=limit)
    return scrip_isins


@router.post("/", response_model=schemas.ScripIsin)
def create_scripisin(
    *,
    db: Session = Depends(deps.get_db),
    scripisin_in: schemas.ScripIsinCreate,
) -> Any:
    """
    Create new scripisin.
    """
    scripisin_in_data = jsonable_encoder(scripisin_in)
    scrip_isin = crud.scripisin.get_by_kwargs(db, scripisin_in_data)
    if scrip_isin:
        raise HTTPException(
            status_code=400,
            detail="The scrip isin already exists in the system.",
        )
    scrip_isin = crud.scripisin.create(db=db, obj_in=scripisin_in)
    return scrip_isin


@router.put("/{id}", response_model=schemas.ScripIsin)
def update_scripisin(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    scripisin_in: schemas.ScripIsinUpdate,
) -> Any:
    """
    Update an scripisin.
    """
    scrip_isin = crud.scripisin.get(db=db, id=id)
    if not scrip_isin:
        raise HTTPException(status_code=404, detail="scrip isin not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    scrip_isin = crud.scripisin.update(db=db, db_obj=scrip_isin, obj_in=scripisin_in)
    return scrip_isin


@router.get("/{id}", response_model=schemas.ScripIsin)
def read_scripisin(
    *,
    db: Session = Depends(deps.get_db),
    id: int
) -> Any:
    """
    Get scripisin by ID.
    """
    scrip_isin = crud.scripisin.get(db=db, id=id)
    if not scrip_isin:
        raise HTTPException(status_code=404, detail="scrip isin not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return scrip_isin


@router.delete("/{id}", response_model=schemas.ScripIsin)
def delete_scripisin(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an scripisin.
    """
    scrip_isin = crud.scripisin.get(db=db, id=id)
    if not scrip_isin:
        raise HTTPException(status_code=404, detail="scrip isin not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    scrip_isin = crud.scripisin.remove(db=db, id=id)
    return scrip_isin