import io
from datetime import date
from typing import Any, List
import polars as pl
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi.encoders import jsonable_encoder

from app import crud, schemas
from app.api import deps
from app.scripts.update_clientaccount import clientaccount_data

router = APIRouter()


@router.get("/", response_model=List[schemas.ClientAccount] | schemas.ClientAccount)
def read_client_accounts(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve client_accounts.
    """
    client_accounts = crud.client_account.get_multi(db, skip=skip, limit=limit)
    return client_accounts


@router.post("/", response_model=schemas.ClientAccount)
def create_client_account(
    *,
    db: Session = Depends(deps.get_db),
    client_account_in: schemas.ClientAccountCreate,
) -> Any:
    """
    Create new client_account.
    """
    client_account_in_data = jsonable_encoder(client_account_in)
    client_account = crud.client_account.get_by_kwargs(db, client_account_in_data)
    if client_account:
        raise HTTPException(
            status_code=400,
            detail="The client_account already exists in the system.",
        )
    client_account = crud.client_account.create(db=db, obj_in=client_account_in)
    return client_account


@router.put("/{id}", response_model=schemas.ClientAccount)
def update_client_account(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    client_account_in: schemas.ClientAccountUpdate,
) -> Any:
    """
    Update an client_account.
    """
    client_account = crud.client_account.get(db=db, id=id)
    if not client_account:
        raise HTTPException(status_code=404, detail="client_account not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    client_account = crud.client_account.update(db=db, db_obj=client_account, obj_in=client_account_in)
    return client_account


@router.get("/{id}", response_model=schemas.ClientAccount)
def read_client_account(
    *,
    db: Session = Depends(deps.get_db),
    id: int
) -> Any:
    """
    Get client_account by ID.
    """
    client_account = crud.client_account.get(db=db, id=id)
    if not client_account:
        raise HTTPException(status_code=404, detail="client_account not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return client_account


@router.delete("/{id}", response_model=schemas.ClientAccount)
def delete_client_account(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an client_account.
    """
    client_account = crud.client_account.get(db=db, id=id)
    if not client_account:
        raise HTTPException(status_code=404, detail="client_account not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    client_account = crud.client_account.remove(db=db, id=id)
    return client_account

@router.post("/update_data")
def update_client_data(
    *,
    db: Session = Depends(deps.get_db),
) -> Any:
    """
    Update an client_account data.
    """
    clientaccount_data(db= db)
    return {"message": "Client account data updated.", "status": "success"}


@router.post("/miles_clientmaster")
def miles_clientmaster(
    *,
    db: Session = Depends(deps.get_pms_db),
    from_date: date = Query(deps.get_current_date())
) -> Any:
    """ 
    Retrieve Active and Deactive Client.
    """
    miles_client_sql = text(f"""SELECT BackOfficeCodeEquity, nseparticipantcode, custbrokacno, A.client_code, pan_no, ClientName, 
                                E.date AS close_DATE, B.SchemeName AS SchemeCodename, '' AS [Check], '' AS [status], '' AS DpChngDate, 
                                '''' + D.DP_ID + D.accountNo AS NewDp, '' AS DPTYPE, '' AS STATUS, '' AS DP_ID, '' AS Poolbank, 
                                '' AS SAVINGBANK, Active, Activedate, city, C.Status_desc, email, D.DefaultAC, SubBrokerCode
                                from HDR_Client A 
                                LEFT JOIN _Scheme B ON A.SchemeCode=B.SchemeCode 
                                INNER JOIN HDR_Client_Status C ON A.status_code = C.status_code 
                                JOIN HDR_DPMast D ON A.client_code = D.client_code 
                                INNER JOIN HDR_Client_Activate E ON A.Client_code = E.Client_code
                                WHERE activedate > '{from_date}' OR activedate <> E.date ORDER BY SCHEMECODENAME, ACTIVEDATE ASC;
                            """)
    
    miles_client_df = pl.read_database(miles_client_sql, db)

    print(miles_client_df.head(5))
    
    active_client_df = miles_client_df.filter(pl.col("Active") == "A", pl.col("DefaultAC") == "Y", 
                                              pl.col("Activedate") > from_date,
                                              pl.col("SubBrokerCode").is_not_null()).sort(
                                                "SchemeCodename", "Activedate"
                                            ).drop("SubBrokerCode", "close_DATE")

    deactive_client_df = miles_client_df.filter(pl.col("Active") == "C", pl.col("SubBrokerCode").is_not_null(),
                                                pl.col("Activedate") != pl.col("close_DATE"),
                                                pl.col("close_DATE") > from_date).sort(
                                                    "SchemeCodename", "close_DATE"
                                                ).drop("SubBrokerCode")
    
    # Convert to pandas
    active_client_pd = active_client_df.to_pandas()
    deactive_client_pd = deactive_client_df.to_pandas()

    # Create in-memory Excel file
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        active_client_pd.to_excel(writer, sheet_name='Active Client', index=False)
        deactive_client_pd.to_excel(writer, sheet_name='Deactive Client', index=False)
    output.seek(0)

    headers = {'Content-Disposition': f'attachment; filename="Miles Client Master {str(deps.get_current_date())}.xlsx"'}
    media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    return StreamingResponse(output, media_type=media_type, headers=headers) 