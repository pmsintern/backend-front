from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.InstrTypMst])
def read_instrument_types(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve instrument type.
    """
    instrument_type = crud.instrtypemaster.get_multi(db, skip=skip, limit=limit)
    return instrument_type


@router.post("/", response_model=schemas.InstrTypMst)
def create_instrument_type(
    *,
    db: Session = Depends(deps.get_db),
    instrument_in: schemas.InstrTypMstCreate,
) -> Any:
    """
    Create new instrument type.
    """
    instrument_in_data = jsonable_encoder(instrument_in)
    instrument_type = crud.instrtypemaster.get_by_kwargs(db, instrument_in_data)
    if instrument_type:
        raise HTTPException(
            status_code=400,
            detail="The instrument type with this instrument already exists in the system.",
        )
    instrument_type = crud.instrtypemaster.create(db=db, obj_in=instrument_in)
    return instrument_type


@router.put("/{id}", response_model=schemas.InstrTypMst)
def update_instrument_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    instrument_in: schemas.InstrTypMstUpdate,
) -> Any:
    """
    Update an instrument type.
    """
    instrument_type = crud.instrtypemaster.get(db=db, id=id)
    if not instrument_type:
        raise HTTPException(status_code=404, detail="Instrument type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    instrument_type = crud.instrtypemaster.update(db=db, db_obj=instrument_type, obj_in=instrument_in)
    return instrument_type


@router.get("/{id}", response_model=schemas.InstrTypMst)
def read_instrument_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get instrument type by ID.
    """
    instrument_type = crud.instrtypemaster.get(db=db, id=id)
    if not instrument_type:
        raise HTTPException(status_code=404, detail="Instrument type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return instrument_type


@router.delete("/{id}", response_model=schemas.InstrTypMst)
def delete_instrument_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an instrument type.
    """
    instrument_type = crud.instrtypemaster.get(db=db, id=id)
    if not instrument_type:
        raise HTTPException(status_code=404, detail="Instrument type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    instrument_type = crud.instrtypemaster.remove(db=db, id=id)
    return instrument_type