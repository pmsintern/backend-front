from typing import Any, List
import pandas as pd
import requests

from fastapi import APIRouter, Depends, HTTPException, Request
from enum import Enum
from sqlalchemy.orm import Session, load_only, defaultload, joinedload
from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse

from app import crud, models, schemas
from app.api import deps
from app.db.session import engine

router = APIRouter()


class ClientStatus(str, Enum):
    active = 'active'
    close = 'close'
    dormat = 'dormat'


@router.get("", response_model=List[schemas.ClientDetail])
def read_clients(
    request: Request,
    db: Session = Depends(deps.get_db),
    UCC: str = None,
    name: str = None,
    symbol: str = None,
    mobile: str = None,
    branch: str = None,
    status: ClientStatus = None,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve client details.
    """
    client_details = crud.clientdetail.get_multi(db, skip=skip, limit=limit)
    if UCC or name or symbol or mobile or branch or status:
        query_param = [models.ClientDetail.active == True, models.ClientHoldings.active == True]
        if UCC:
            query_field = models.ClientHoldings.UCC
            # active = models.ClientHoldings.active
            query_param.append(query_field.ilike(f"%{UCC}%"))
        if name:
            query_field = models.ClientDetail.applicant_name
            # active = models.ClientDetail.active
            query_param.append(query_field.ilike(f"%{name}%"))
        if symbol:
            print(symbol)
            sym_resp = requests.get("http://analytic_service/api/v1/analytics/derivatives/symbol_type/?symbol=RELIANCE")
            symbol_type = sym_resp.json()
            isin = symbol_type.get("isin")
            query_field = models.ClientHoldings.isin_code
            # active = models.ClientHoldings.active
            query_param.append(query_field.ilike(f"%{isin}%"))
        if mobile:
            query_field = models.ClientDetail.mobile
            # active = models.ClientDetail.active
            query_param.append(query_field.ilike(f"%{mobile}%"))
        if branch:
            query_field = models.ClientDetail.branch_name
            # active = models.ClientDetail.active
            query_param.append(query_field.ilike(f"%{branch}%"))
        if status:
            print(status.value)
            query_field = models.ClientDetail.client_status
            # active = models.ClientDetail.active
            query_param.append(query_field.ilike(f"%{status.value}%"))
        client_by_isin = db.query(models.ClientDetail, models.ClientHoldings).filter(*query_param)\
                                    .join(models.ClientDetail, models.ClientHoldings.UCC == models.ClientDetail.UCC)\
                                    .options(load_only(models.ClientDetail.UCC, models.ClientDetail.applicant_name, \
                                    models.ClientDetail.mobile),load_only(models.ClientHoldings.isin_code, \
                                    models.ClientHoldings.free_qty, models.ClientHoldings.pledge_qty, models.ClientHoldings.demat_qty, \
                                    models.ClientHoldings.lockin_qty, models.ClientHoldings.remat_qty, models.ClientHoldings.total_qty, \
                                    models.ClientHoldings.closing_price, models.ClientHoldings.total_val)).statement
        client_details_df = pd.read_sql(client_by_isin, engine)
        client_details_df.drop(['id', 'id_1'], axis=1,  inplace=True)
        if client_details_df.empty:
            raise HTTPException(status_code=404, detail="Data not found")        
        return StreamingResponse(iter([client_details_df.to_csv(index=False)]), media_type="application/csv", \
                                headers={"Content-Disposition": f"attachment; filename=data.csv"})
    return client_details


@router.post("", response_model=schemas.ClientDetail)
async def create_client(
    *,
    db: Session = Depends(deps.get_db),
    client_detail_in: schemas.ClientDetailCreate,
) -> Any:
    """
    Create new client details.
    """
    # client_detail_in_data = jsonable_encoder(client_detail_in)
    client_detail = crud.clientdetail.get_by_ucc(db, ucc = tuple(client_detail_in.UCC)).first()
    if client_detail:
        raise HTTPException(
            status_code=400,
            detail="The client already exists in the system."
        )
    client_detail = crud.clientdetail.create(db=db, obj_in=client_detail_in)
    return client_detail


@router.get("/{id}", response_model=schemas.ClientDetail)
def read_client(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get client detail by ID.
    """
    client_detail = crud.clientdetail.get(db=db, id=id)
    if not client_detail:
        raise HTTPException(status_code=404, detail="Client not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return client_detail