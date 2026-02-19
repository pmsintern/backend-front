from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.SerTypMst])
def read_series_types(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve series type.
    """
    series_type = crud.seriestypemaster.get_multi(db, skip=skip, limit=limit)
    return series_type


@router.post("/", response_model=schemas.SerTypMst)
def create_series_type(
    *,
    db: Session = Depends(deps.get_db),
    series_in: schemas.SerTypMstCreate,
) -> Any:
    """
    Create new series type.
    """
    series_in_data = jsonable_encoder(series_in)
    series_type = crud.seriestypemaster.get_by_kwargs(db, series_in_data)
    if series_type:
        raise HTTPException(
            status_code=400,
            detail="The series type with this series already exists in the system.",
        )
    series_type = crud.seriestypemaster.create(db=db, obj_in=series_in)
    return series_type


@router.put("/{id}", response_model=schemas.SerTypMst)
def update_series_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    series_in: schemas.SerTypMstUpdate,
) -> Any:
    """
    Update an series type.
    """
    series_type = crud.seriestypemaster.get(db=db, id=id)
    if not series_type:
        raise HTTPException(status_code=404, detail="series type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    series_type = crud.seriestypemaster.update(db=db, db_obj=series_type, obj_in=series_in)
    return series_type


@router.get("/{id}", response_model=schemas.SerTypMst)
def read_series_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get series type by ID.
    """
    series_type = crud.seriestypemaster.get(db=db, id=id)
    if not series_type:
        raise HTTPException(status_code=404, detail="series type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return series_type


@router.delete("/{id}", response_model=schemas.SerTypMst)
def delete_series_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an series type.
    """
    series_type = crud.seriestypemaster.get(db=db, id=id)
    if not series_type:
        raise HTTPException(status_code=404, detail="series type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    series_type = crud.seriestypemaster.remove(db=db, id=id)
    return series_type