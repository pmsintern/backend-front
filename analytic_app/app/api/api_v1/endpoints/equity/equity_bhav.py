from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.EquityDailyBhav])
def read_equity_bhavs(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve equity daily bhav.
    """
    # equity_bhav = crud.equitydailybhav.get_multi(db, skip=skip, limit=limit)
    stmt  = select(models.EquityDailyBhav).options(joinedload(models.EquityDailyBhav.equity_symbol),\
                                                       joinedload(models.EquityDailyBhav.equity_exchange))\
                                                       .order_by(models.EquityDailyBhav.id).offset(skip).limit(limit)
    equity_bhav = db.scalars(stmt).unique().all()
    return equity_bhav


# @router.post("/", response_model=schemas.EquityDailyBhav)
# def create_equity_bhav(
#     *,
#     db: Session = Depends(deps.get_db),
#     equity_bhav_in: schemas.EquityDailyBhavCreate,
# ) -> Any:
#     """
#     Create new equity daily bhav.
#     """
#     print(equity_bhav_in.symbol_type)
#     symbol_insts = crud.symtypemaster.get_by_kwargs(db, {"symbol_type": equity_bhav_in.symbol_type})
#     trade_date = equity_bhav_in.trade_date
#     equity_sym_in_data = {"symbol_type_id": symbol_insts.id, "trade_date": trade_date}
#     equity_sym = crud.equitysymdaily.get_by_kwargs(db, equity_sym_in_data)
#     if equity_sym:
#         print("The equity_sym already exists in the system.")
#     else:
#         equity_sym = crud.equitysymdaily.create_from_dict(db,  obj_in_data = equity_sym_in_data)
#     equity_bhav_in_data = jsonable_encoder(equity_bhav_in)
#     equity_bhav_in_data.update({"eq_sym_id": equity_sym.id})
    
#     exchange_insts = crud.exgtypemaster.get_by_kwargs(db, {"exchange_type": equity_bhav_in.exchange_type})
#     series_insts = crud.seriestypemaster.get_by_kwargs(db, {"series_type": equity_bhav_in.series_type})
#     equity_exg_in_data = {"exchange_type_id": exchange_insts.id, "series_type_id": series_insts.id, "eq_sym_id": equity_sym.id}
#     equity_exg = crud.equityexgandser.get_by_kwargs(db, equity_exg_in_data)
#     if equity_exg:
#         print("The equity_exg already exists in the system.")
#     else:
#         equity_exg = crud.equityexgandser.create_from_dict(db, obj_in_data = equity_exg_in_data)
#     equity_bhav_in_data.update({"eq_es_id": equity_exg.id})

#     poplist = ["symbol_type", "trade_date", "exchange_type", "series_type"]
#     for key in poplist:
#         equity_bhav_in_data.pop(key, f"{key} is not in dict.")

#     print(equity_bhav_in_data)
#     equity_bhav = crud.equitydailybhav.get_by_kwargs(db, equity_bhav_in_data)
#     if equity_bhav:
#         raise HTTPException(
#             status_code=400,
#             detail="The entry already exists in the system.",
#         )
#     equity_bhav = crud.equitydailybhav.create_from_dict(db=db, obj_in_data=equity_bhav_in_data)
#     return equity_bhav


@router.get("/{id}", response_model=schemas.EquityDailyBhav)
def read_equity_bhav(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get equity daily bhav by ID.
    """
    # equity_bhav = crud.equitydailybhav.get(db=db, id=id)
    stmt = select(models.EquityDailyBhav).options(joinedload(models.EquityDailyBhav.equity_symbol),\
                                                        joinedload(models.EquityDailyBhav.equity_exchange)).\
                                                        filter(models.EquityDailyBhav.id == id)
    equity_bhav = db.scalars(stmt).unique().first()
    if not equity_bhav:
        raise HTTPException(status_code=404, detail="Entry not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return equity_bhav
