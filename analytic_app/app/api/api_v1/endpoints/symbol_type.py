from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.SymTypMst] | schemas.SymTypMst)
def read_symbol_types(
    db: Session = Depends(deps.get_db),
    symbol: str = None,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve symbol type.
    """
    if symbol:
        symbol_type = crud.symtypemaster.get_by_kwargs(db, {"symbol_type": symbol})
    else:
        symbol_type = crud.symtypemaster.get_multi(db, skip=skip, limit=limit)
    return symbol_type


@router.post("/", response_model=schemas.SymTypMst)
def create_symbol_type(
    *,
    db: Session = Depends(deps.get_db),
    symbol_in: schemas.SymTypMstCreate,
) -> Any:
    """
    Create new symbol type.
    """
    symbol_in_data = jsonable_encoder(symbol_in)
    symbol_type = crud.symtypemaster.get_by_kwargs(db, symbol_in_data)
    if symbol_type:
        raise HTTPException(
            status_code=400,
            detail="The symbol type with this symbol already exists in the system.",
        )
    symbol_type = crud.symtypemaster.create(db=db, obj_in=symbol_in)
    return symbol_type


@router.put("/{id}", response_model=schemas.SymTypMst)
def update_symbol_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    symbol_in: schemas.SymTypMstUpdate,
) -> Any:
    """
    Update an symbol type.
    """
    symbol_type = crud.symtypemaster.get(db=db, id=id)
    if not symbol_type:
        raise HTTPException(status_code=404, detail="Symbol type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    symbol_type = crud.symtypemaster.update(db=db, db_obj=symbol_type, obj_in=symbol_in)
    return symbol_type


@router.get("/{id}", response_model=schemas.SymTypMst)
def read_symbol_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int
) -> Any:
    """
    Get symbol type by ID.
    """
    symbol_type = crud.symtypemaster.get(db=db, id=id)
    if not symbol_type:
        raise HTTPException(status_code=404, detail="Symbol type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return symbol_type


@router.delete("/{id}", response_model=schemas.SymTypMst)
def delete_symbol_type(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an symbol type.
    """
    symbol_type = crud.symtypemaster.get(db=db, id=id)
    if not symbol_type:
        raise HTTPException(status_code=404, detail="Symbol type not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    symbol_type = crud.symtypemaster.remove(db=db, id=id)
    return symbol_type