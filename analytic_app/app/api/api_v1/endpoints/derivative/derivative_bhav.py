from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select

from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/", response_model=List[schemas.DerivativeDailyBhav])
def read_derivative_bhavs(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve derivative daily bhav.
    """
    # derivative_bhav = crud.derivativedailybhav.get_multi(db, skip=skip, limit=limit)
    stmt  = select(models.DerivativeDailyBhav).options(joinedload(models.DerivativeDailyBhav.derivative_instrument),\
                                                       joinedload(models.DerivativeDailyBhav.derivative_option))\
                                                       .order_by(models.DerivativeDailyBhav.id).offset(skip).limit(limit)
    derivative_bhav = db.scalars(stmt).unique().all()
    return derivative_bhav


# @router.post("/", response_model=schemas.DerivativeDailyBhav)
# def create_derivative_bhav(
#     *,
#     db: Session = Depends(deps.get_db),
#     derivative_bhav_in: schemas.DerivativeDailyBhavCreate,
# ) -> Any:
#     """
#     Create new derivative daily bhav.
#     """
#     print(derivative_bhav_in.instrument_type)
#     instrument_insts = crud.instrtypemaster.get_by_kwargs(db, {"instrument_type": derivative_bhav_in.instrument_type})
#     symbol_insts = crud.symtypemaster.get_by_kwargs(db, {"symbol_type": derivative_bhav_in.symbol_type})
#     expiry_date = derivative_bhav_in.expiry_date
#     trade_date = derivative_bhav_in.trade_date
#     derivative_instr_in_data = {"instrument_type_id": instrument_insts.id,"symbol_type_id": symbol_insts.id,
#                                 "expiry_date": expiry_date, "trade_date": trade_date}
#     derivative_instr = crud.derivativeinstrdaily.get_by_kwargs(db, derivative_instr_in_data)
#     if derivative_instr:
#         print("The derivative_instr already exists in the system.")
#     else:
#         derivative_instr = crud.derivativeinstrdaily.create_from_dict(db,  obj_in_data = derivative_instr_in_data)
#     derivative_bhav_in_data = jsonable_encoder(derivative_bhav_in)
#     derivative_bhav_in_data.update({"der_instr_id": derivative_instr.id})
    
#     if instrument_insts.instrument_type in ["OPTIDX","OPTSTK"]:
#         strike_price = derivative_bhav_in.strike_price
#         option_insts = crud.opttypemaster.get_by_kwargs(db, {"option_type": derivative_bhav_in.option_type})
#         derivative_opt_in_data = {"strike_price": str(strike_price), "option_type_id": option_insts.id,"der_instr_id": derivative_instr.id}
#         derivative_opt = crud.derivativeopt.get_by_kwargs(db, derivative_opt_in_data)
#         if derivative_opt:
#             print("The derivative_opt already exists in the system.")
#         else:
#             derivative_opt = crud.derivativeopt.create_from_dict(db, obj_in_data = derivative_opt_in_data)
#         derivative_bhav_in_data.update({"der_opt_id": derivative_opt.id})

#     poplist = ["instrument_type", "symbol_type", "expiry_date", "trade_date", "strike_price", "option_type"]
#     for key in poplist:
#         derivative_bhav_in_data.pop(key, f"{key} is not in dict.")

#     print(derivative_bhav_in_data)
#     derivative_bhav = crud.derivativedailybhav.get_by_kwargs(db, derivative_bhav_in_data)
#     if derivative_bhav:
#         raise HTTPException(
#             status_code=400,
#             detail="The entry already exists in the system.",
#         )
#     derivative_bhav = crud.derivativedailybhav.create_from_dict(db=db, obj_in_data=derivative_bhav_in_data)
#     return derivative_bhav


@router.get("/{id}", response_model=schemas.DerivativeDailyBhav)
def read_derivative_bhav(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get derivative daily bhav by ID.
    """
    # derivative_bhav = crud.derivativedailybhav.get(db=db, id=id)
    stmt = select(models.DerivativeDailyBhav).options(joinedload(models.DerivativeDailyBhav.derivative_instrument),\
                                                        joinedload(models.DerivativeDailyBhav.derivative_option)).\
                                                        filter(models.DerivativeDailyBhav.id == id)
    derivative_bhav = db.scalars(stmt).unique().first()
    if not derivative_bhav:
        raise HTTPException(status_code=404, detail="Entry not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return derivative_bhav
