from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.Family] | schemas.Family)
def read_families(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve families.
    """
    families = crud.family.get_multi(db, skip=skip, limit=limit)
    return families


@router.post("/", response_model=schemas.Family)
def create_family(
    *,
    db: Session = Depends(deps.get_db),
    family_in: schemas.FamilyCreate,
) -> Any:
    """
    Create new family.
    """
    family_in_data = jsonable_encoder(family_in)
    family = crud.family.get_by_kwargs(db, family_in_data)
    if family:
        raise HTTPException(
            status_code=400,
            detail="The family already exists in the system.",
        )
    family = crud.family.create(db=db, obj_in=family_in)
    return family


@router.put("/{id}", response_model=schemas.Family)
def update_family(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    family_in: schemas.FamilyUpdate,
) -> Any:
    """
    Update an family.
    """
    family = crud.family.get(db=db, id=id)
    if not family:
        raise HTTPException(status_code=404, detail="family not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    family = crud.family.update(db=db, db_obj=family, obj_in=family_in)
    return family


@router.get("/{id}", response_model=schemas.Family)
def read_family(
    *,
    db: Session = Depends(deps.get_db),
    id: int
) -> Any:
    """
    Get family by ID.
    """
    family = crud.family.get(db=db, id=id)
    if not family:
        raise HTTPException(status_code=404, detail="family not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return family


@router.delete("/{id}", response_model=schemas.Family)
def delete_family(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an family.
    """
    family = crud.family.get(db=db, id=id)
    if not family:
        raise HTTPException(status_code=404, detail="family not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    family = crud.family.remove(db=db, id=id)
    return family