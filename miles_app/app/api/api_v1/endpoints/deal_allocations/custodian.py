from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.Custodian] | schemas.Custodian)
def read_custodians(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve custodians.
    """
    custodians = crud.custodian.get_multi(db, skip=skip, limit=limit)
    return custodians


@router.post("/", response_model=schemas.Custodian)
def create_custodian(
    *,
    db: Session = Depends(deps.get_db),
    custodian_in: schemas.CustodianCreate,
) -> Any:
    """
    Create new custodian.
    """
    custodian_in_data = jsonable_encoder(custodian_in)
    custodian = crud.custodian.get_by_kwargs(db, custodian_in_data)
    if custodian:
        raise HTTPException(
            status_code=400,
            detail="The custodian already exists in the system.",
        )
    custodian = crud.custodian.create(db=db, obj_in=custodian_in)
    return custodian


@router.put("/{id}", response_model=schemas.Custodian)
def update_custodian(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    custodian_in: schemas.CustodianUpdate,
) -> Any:
    """
    Update an custodian.
    """
    custodian = crud.custodian.get(db=db, id=id)
    if not custodian:
        raise HTTPException(status_code=404, detail="custodian not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    custodian = crud.custodian.update(db=db, db_obj=custodian, obj_in=custodian_in)
    return custodian


@router.get("/{id}", response_model=schemas.Custodian)
def read_custodian(
    *,
    db: Session = Depends(deps.get_db),
    id: int
) -> Any:
    """
    Get custodian by ID.
    """
    custodian = crud.custodian.get(db=db, id=id)
    if not custodian:
        raise HTTPException(status_code=404, detail="custodian not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return custodian


@router.delete("/{id}", response_model=schemas.Custodian)
def delete_custodian(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an custodian.
    """
    custodian = crud.custodian.get(db=db, id=id)
    if not custodian:
        raise HTTPException(status_code=404, detail="custodian not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    custodian = crud.custodian.remove(db=db, id=id)
    return custodian