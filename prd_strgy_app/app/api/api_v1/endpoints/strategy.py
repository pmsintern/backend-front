import polars as pl
import pandas as pd
from io import BytesIO

from typing import Any, List
from datetime import date

from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import StreamingResponse
from enum import Enum
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.api import deps
from app.core.config import settings


router = APIRouter()


class Instrument(str, Enum):
    all = 'All'
    future = 'Future'
    option = 'Option'


class OptionType(str, Enum):
    all = 'All'
    call = 'CE'
    put = 'PE'


class Expiry_month(str, Enum):
    Jan = "01"
    Feb = "02"
    Mar = "03"
    Apr = "04"
    may = "05"
    Jun = "06"
    Jul = "07"
    Aug = "08"
    Sep = "09"
    Oct = "10"
    Nov = "11"
    Dec = "12"

@router.get("/get_excel")
async def get_excel(
    *,
    db: Session = Depends(deps.get_db),
    share: str,
    start_date: date = Query(deps.get_current_date()),
    end_date: date = Query(deps.get_current_date()),
    instrument: Instrument = None,
    high: int = None,
    low: int = None,
    option_type: OptionType = None,
    expiry_month: Expiry_month = None,
    expiry_year: str = None
) -> Any:
    share = share.upper()
    cm_query = text(f"""
                    Select symbol, series, open, high, low, close, last, prev_close, tot_trd_qty, tot_trd_val, trd_date, tot_trds 
                    from public.cm_bhav where symbol = '{share}' and trd_date between '{start_date}' and '{end_date}' order by trd_date asc;
                    """)
    
    signal_tp_query = text(f"""
                           Select record_date, stock_name, cmp, rsi, signal_top, signal_bottom from public.signal_top_bottom 
                           where stock_name = '{share}' and record_date between '{start_date}' and '{end_date}' order by record_date asc;
                        """)
    
    if instrument:
        fo_filter = [f"""Select symbol, expiry_dt, strike_pr, option_typ, open, high, low, close, settle_pr, contracts, val_in_lakh, 
                    open_int, cng_in_oi, timestamp from public.fo_bhav where symbol = '{share}' and timestamp between '{start_date}' 
                    and '{end_date}'"""]
        
        oi_analysis_filter = [f"""Select identifier, record_date, close, open_int, timestamp_previous, close_previous, open_int_previous, 
                              final_close, final_oi, "BUILDUP", "UNWINDING" from public.oi_analysis where record_date 
                              between '{start_date}' and '{end_date}'"""]

        if instrument is Instrument.future:
            fo_filter.append("and instrument in ('FUTIDX','FUTSTK','IDF','STF')")
        elif instrument is Instrument.option:
            fo_filter.append("and instrument in ('OPTIDX','OPTSTK','IDO','STO')")
        else:
            fo_filter.append("and instrument in ('FUTIDX','FUTSTK','IDF','STF','OPTIDX','OPTSTK','IDO','STO')")

        if high:
            fo_filter.append(f"and high <= {high}")
        if low:
            fo_filter.append(f"and low >= {low}")

        if (instrument is Instrument.option) or (instrument is Instrument.all):
            if option_type:
                if option_type is OptionType.call:
                    fo_filter.append("and option_typ in ('CE')")
                elif option_type is OptionType.put:
                    fo_filter.append("and option_typ in ('PE')")
                else:
                    fo_filter.append("and option_typ in ('XX','CE','PE')")

        if expiry_month:
            if expiry_year:
                fo_filter.append(f"""and (identifier like '%{share}___-{expiry_month.name}-{expiry_year}%' or identifier like 
                                 '%{share}_{expiry_year}-{expiry_month.value}-__%')""")
                oi_analysis_filter.append(f"""and (identifier like '%{share}___-{expiry_month.name}-{expiry_year}%' or identifier like 
                                          '%{share}_{expiry_year}-{expiry_month.value}-__%')""")
            else:
                raise HTTPException(status_code=400, detail="expiry_month parameter need expiry_year!")
        else:
            oi_analysis_filter.append(f"and identifier like '%\\_{share}\\_%'")

        fo_query = text(' '.join(fo_filter) + " order by timestamp asc;")
        
        oi_analysis_query = text(' '.join(oi_analysis_filter) + " order by record_date asc;")

        fo_df = pl.read_database(fo_query, db)
        oi_analysis_df = pl.read_database(oi_analysis_query, db)

        fo_df_pandas = fo_df.to_pandas()
        oi_analysis_df_pandas = oi_analysis_df.to_pandas()
    
    cm_df = pl.read_database(cm_query, db)
    signal_tp_df = pl.read_database(signal_tp_query, db)

    cm_df_pandas = cm_df.to_pandas()
    signal_tp_df_pandas = signal_tp_df.to_pandas()

    # print("cm", cm_query)
    # print("fo", fo_query)
    # print("signal", signal_tp_query)
    # print("oi", oi_analysis_query)

    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        cm_df_pandas.to_excel(writer, sheet_name='cm_bhav', index=False)
        signal_tp_df_pandas.to_excel(writer, sheet_name='signal_top_bottom', index=False)
        if instrument:
            fo_df_pandas.to_excel(writer, sheet_name='fo_bhav', index=False)
            oi_analysis_df_pandas.to_excel(writer, sheet_name='oi_analysis', index=False)

    buffer.seek(0)


    if buffer.getvalue() == b'':
        return {"message": "Excel file is empty. No data to include."}

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=Prd_Strgy.xlsx"}
    )


    
