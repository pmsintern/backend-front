from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder

# from app import crud, models, schemas
from app.api import deps
from app.utils.pms_utils import scheme_list_pms
import polars as pl
from fastapi.responses import StreamingResponse
from datetime import date


router = APIRouter()


@router.get("/")
async def valuation_rep(
    *,
    db: Session = Depends(deps.get_pms_db),
    family_code: str = Query("C", enum=['C','F']),
    scheme: str  = Query("DRChoksey Alpha Invest", enum=scheme_list_pms()),
    to_date: date = Query(deps.get_current_date())
) -> Any:
    if scheme != 'All':
        scheme_code_sql = text(f"select SchemeCode from HDR_Scheme where SchemeName = '{scheme}';")
        scheme_code = pl.read_database(scheme_code_sql, db)["SchemeCode"][0]
    else:
        scheme_code = 0
    valuation_sql = text(f"EXEC dbo.Pms_ClientCodes_ValuationReport @mfamclient = '{family_code}', @schemecode = '{scheme_code}', @todate = '{to_date}';")
    # print("ye lavde",valuation_sql)
    valuation_df = pl.read_database(valuation_sql, db)
    # valuation_df.fillna(0.0, inplace=True)

    # Use a window function to calculate the total_mkvalue and new_mkvalue in one step, scaled by 100
    valuation_df = valuation_df.with_columns(
        ((pl.col('mktvalue') / pl.col('mktvalue').sum().over('backofficecodeequity')) * 100).alias('mreturn')
    )

    # print("final",valuation_df.head(5))
    if valuation_df.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([valuation_df.write_csv()]), media_type="application/csv", \
                            headers={'Content-Disposition': 'attachment; filename="Valuation Report(PMS).csv"'})
