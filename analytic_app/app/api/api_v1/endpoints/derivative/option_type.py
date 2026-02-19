from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.OptTypMst])
def read_option_types(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve option type.
    """
    option_type = crud.opttypemaster.get_multi(db, skip=skip, limit=limit)
    return option_type


@router.post("/", response_model=schemas.OptTypMst)
def create_option_type(
    *,
    db: Session = Depends(deps.get_db),
    option_in: schemas.OptTypMstCreate,
) -> Any:
    """
    Create new option type.
    """
    option_in_data = jsonable_encoder(option_in)
    option_type = crud.opttypemaster.get_by_kwargs(db, option_in_data)
    if option_type:
        raise HTTPException(
            status_code=400,
            detail="The option type with this option already exists in the system.",
        )
    option_type = crud.opttypemaster.create(db=db, obj_in=option_in)
    return option_type


@router.put("/{id}", response_model=schemas.OptTypMst)
def update_option_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    option_in: schemas.OptTypMstUpdate,
) -> Any:
    """
    Update an option type.
    """
    option_type = crud.opttypemaster.get(db=db, id=id)
    if not option_type:
        raise HTTPException(status_code=404, detail="Option type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    option_type = crud.opttypemaster.update(db=db, db_obj=option_type, obj_in=option_in)
    return option_type


@router.get("/{id}", response_model=schemas.OptTypMst)
def read_option_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get option type by ID.
    """
    option_type = crud.opttypemaster.get(db=db, id=id)
    if not option_type:
        raise HTTPException(status_code=404, detail="Option type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return option_type


@router.delete("/{id}", response_model=schemas.OptTypMst)
def delete_option_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an option type.
    """
    option_type = crud.opttypemaster.get(db=db, id=id)
    if not option_type:
        raise HTTPException(status_code=404, detail="Option type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    option_type = crud.opttypemaster.remove(db=db, id=id)
    return option_type