from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.Strategy] | schemas.Strategy)
def read_strategies(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve strategies.
    """
    strategies = crud.strategy.get_multi(db, skip=skip, limit=limit)
    return strategies


@router.post("/", response_model=schemas.Strategy)
def create_strategy(
    *,
    db: Session = Depends(deps.get_db),
    strategy_in: schemas.StrategyCreate,
) -> Any:
    """
    Create new strategy.
    """
    strategy_in_data = jsonable_encoder(strategy_in)
    strategy = crud.strategy.get_by_kwargs(db, strategy_in_data)
    if strategy:
        raise HTTPException(
            status_code=400,
            detail="The strategy already exists in the system.",
        )
    strategy = crud.strategy.create(db=db, obj_in=strategy_in)
    return strategy


@router.put("/{id}", response_model=schemas.Strategy)
def update_strategy(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    strategy_in: schemas.StrategyUpdate,
) -> Any:
    """
    Update an strategy.
    """
    strategy = crud.strategy.get(db=db, id=id)
    if not strategy:
        raise HTTPException(status_code=404, detail="strategy not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    strategy = crud.strategy.update(db=db, db_obj=strategy, obj_in=strategy_in)
    return strategy


@router.get("/{id}", response_model=schemas.Strategy)
def read_strategy(
    *,
    db: Session = Depends(deps.get_db),
    id: int
) -> Any:
    """
    Get strategy by ID.
    """
    strategy = crud.strategy.get(db=db, id=id)
    if not strategy:
        raise HTTPException(status_code=404, detail="strategy not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return strategy


@router.delete("/{id}", response_model=schemas.Strategy)
def delete_strategy(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an strategy.
    """
    strategy = crud.strategy.get(db=db, id=id)
    if not strategy:
        raise HTTPException(status_code=404, detail="strategy not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    strategy = crud.strategy.remove(db=db, id=id)
    return strategy