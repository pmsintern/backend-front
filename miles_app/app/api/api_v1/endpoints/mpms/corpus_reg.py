from typing import Any
from datetime import date
import polars as pl

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder

# from app import crud, models, schemas
from app.api import deps

router = APIRouter()


@router.get("/register_rep")
async def register_rep(
    *,
    db: Session = Depends(deps.get_pms_db),
    to_date: date = Query(deps.get_current_date())
) -> Any:
    register_rep_sql = text(f"""
                                select ClientCode, B.BACKOFFICECODEEQUITY, B.CLIENTNAME ,D.SchemeName AS SchemeCodename , VoucherDate, 
                                case 
                                when narration like'MUTUAL FUND%' THEN 'MUTUAL FUND IN' 
                                WHEN narration  LIKE 'EQUITY CORPUS%' THEN 'EQUITY CORPUS IN'
                                ELSE 'CASH CORPUS IN' END AS 'CORPUS_TYPE' ,
                                CAST(abs(amount) AS decimal(10,0)) AMOUNT, A.NARRATION 
                                from trn_ledger A INNER JOIN HDR_Client B ON A.ClientCode = B.client_code
                                Left join HDR_Scheme D on b.SchemeCode=D.SchemeCode  
                                where AccountCode = '264' and drcr ='C' AND VoucherDate >= '{to_date}'

                                UNION ALL 

                                select ClientCode, B.BACKOFFICECODEEQUITY, B.CLIENTNAME ,D.SchemeName AS SchemeCodename , VoucherDate, 
                                case 
                                when narration like'MUTUAL FUND%' THEN 'MUTUAL FUND OUT' 
                                WHEN narration  LIKE 'EQUITY CORPUS%' THEN 'EQUITY CORPUS OUT'
                                ELSE 'CASH CORPUS OUT' END AS 'CORPUS_TYPE' ,
                                CAST(abs(amount) AS decimal(10,0)) AMOUNT, Narration
                                from trn_ledger A INNER JOIN HDR_Client B ON A.ClientCode = B.client_code
                                Left join HDR_Scheme D on b.SchemeCode=D.SchemeCode  
                                where AccountCode = '264' and drcr ='D' AND VoucherDate >= '{to_date}'
                            """)
    register_rep_df = pl.read_database(register_rep_sql, db)

    # print(nav_bal_df.head(5))
    if register_rep_df.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([register_rep_df.write_csv()]), media_type="application/csv", \
                            headers={'Content-Disposition': f'attachment; filename="Corpus Register (PMS){to_date}.csv"'})