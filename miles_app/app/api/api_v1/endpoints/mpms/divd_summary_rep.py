import io
from typing import Any
from datetime import date
import polars as pl
import pandas as pd

from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder

# from app import crud, models, schemas
from app.api import deps


router = APIRouter()


@router.get("/")
async def divd_summary_rep(
    *,
    db: Session = Depends(deps.get_pms_db),
    from_date: date = Query(deps.get_current_date()),
) -> Any:
    date_str = date.today().strftime("%d-%m-%Y")

    divd_received_sql = text(f"""Select B.clientname, backofficecodeequity, B.client_code, FORMAT(voucherdate, 'dd-MM-yyyy'), Source, DrCr, 
                                Amount, Narration from trn_ledger A inner join hdr_client B on a.clientcode = b.client_code 
                                where narration like '%dividend%' and voucherdate >= '{from_date}' AND DrCr = 'D' and source in ('RP','TJ') 
                                order by ledgerno;""")

    divd_recieved_df = pl.read_database(divd_received_sql, db)

    divd_receivable_sql = text(f"""Select B.clientname, backofficecodeequity, B.client_code, FORMAT(voucherdate, 'dd-MM-yyyy'), Source, DrCr, 
                                Abs(Amount) as Amount, Narration from trn_ledger A inner join hdr_client B on a.clientcode = b.client_code 
                                where narration like '%dividend%' and voucherdate >= '{from_date}' AND DrCr = 'C' and source in ('ED')
                                order by ledgerno;""")

    divd_receivable_df = pl.read_database(divd_receivable_sql, db)

    if divd_recieved_df.is_empty() and divd_receivable_df.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")

    # Create in-memory Excel file
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        if not divd_recieved_df.is_empty():
            divd_recieved_df_pd = divd_recieved_df.to_pandas()
            divd_recieved_df_pd.to_excel(writer, sheet_name='Dividend and TDS', index=False)
        if not divd_receivable_df.is_empty():
            divd_receivable_df_pd = divd_receivable_df.to_pandas()
            divd_receivable_df_pd.to_excel(writer, sheet_name='Dividend Receivable ', index=False)
    output.seek(0)

    headers = {'Content-Disposition': f'attachment; filename="Dividend Summary Report_{str(date_str)}.xlsx"'}
    media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    return StreamingResponse(output, media_type=media_type, headers=headers)
