import io
from typing import Any
from datetime import date
import polars as pl
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse

# from app import crud, models, schemas
from app.api import deps

router = APIRouter()


# @router.get("/broker_summary_report")
# async def broker_summary_report(
#     *,
#     db: Session = Depends(deps.get_pms_db),
#     from_date: date = Query(deps.get_current_date()),
#     till_date: date = Query(deps.get_current_date())
# ) -> Any:
#     """
#     Get broker summary report.
#     """
#     date_str = till_date.strftime("%d%m%Y")

#     broker_summ_query = text(f"""
#                                 SELECT a.brok_code, d.Brok_Name, c.BackOfficeCodeEquity, 'EQ' AS Equity, c.clientname, e.SchemeName, BILL_NO, 
#                                 FORMAT(A.BILL_DATE, 'MMM-yyyy') as MTH, CONVERT(VARCHAR,A.BILL_DATE,103) as date , b.ISINDemat, b.shortname, tran_type, 
#                                 deliv_qty, tran_rate as net_rate, Amount as Net_Amount, mark_rate, STT from dtl_bill (Nolock) a, exchonline (Nolock) b, 
#                                 hdr_client (Nolock) c, HDR_Broker D, HDR_Scheme e where a.scrip_code = b.scrip_key 
#                                 and a.client_code = c.client_code and a.brok_code = d.brok_code and c.SchemeCode=e.SchemeCode
#                                 AND bill_date between '{from_date}' and '{till_date}' 
#                                 and bill_no NOT like ('WITHDRAWAL%') 
#                                 AND bill_no NOT like ('OPENING%') 
#                                 AND bill_no NOT like ('DMERG%') 
#                                 AND bill_no NOT like ('BONUS%') 
#                                 AND bill_no NOT like ('SPLIT%') 
#                                 ORDER BY A.BILL_DATE, Backofficecodeequity;
#                             """)
    
#     broker_summ_df = pl.read_database(broker_summ_query, db)

#     broker_summ_df = broker_summ_df.with_columns(
#         pl.col("net_rate").cast(pl.Float64).round(4),
#         pl.col("Net_Amount").cast(pl.Float64).round(4),
#         pl.col("mark_rate").cast(pl.Float64).round(4),
#         (pl.col("deliv_qty")*pl.col("mark_rate")).cast(pl.Float64).round(2).alias("Amount"),
#     ).with_columns(
#         (pl.when(pl.col("tran_type") == "B")
#         .then((pl.col("net_rate")-pl.col("mark_rate"))*pl.col("deliv_qty"))
#         .otherwise((pl.col("mark_rate")-pl.col("net_rate"))*pl.col("deliv_qty")))
#         .round(2).alias("Adulterate_Charges"),
#         (pl.col("Amount")*(0.00325/100)).round(2).alias("Ex Trn Chrg"),
#         (pl.col("Amount")*(0.0001/100)).round(2).alias("SEBI TOT"),
#         pl.when(pl.col("tran_type") == "B")
#         .then((pl.col("Amount")*(0.015/100))).otherwise(pl.lit(0.0))
#         .round(2).alias("Stamp Duty"),
#     ).with_columns(
#         (pl.col("Adulterate_Charges") - pl.col("Stamp Duty")).round(2).alias("GST_Charges"),
#     ).with_columns(
#         (pl.col("GST_Charges")/1.18).round(2).alias("Total Charges")
#     ).with_columns(
#         (pl.col("Total Charges") - (pl.col("Ex Trn Chrg")+pl.col("SEBI TOT"))).round(2).alias("Brokerage")
#     ).select([
#         "brok_code", "Brok_Name", "BackOfficeCodeEquity", "Equity", "clientname", "MTH", "SchemeName", "BILL_NO", "date", \
#         "ISINDemat", "shortname", "tran_type", "deliv_qty", "mark_rate", "Amount", "net_rate", "Net_Amount", "STT", "Brokerage", \
#         "Ex Trn Chrg", "SEBI TOT", "Stamp Duty"
#     ])

#     if broker_summ_df.is_empty():
#         raise HTTPException(status_code=404, detail="Data not found")        
#     return StreamingResponse(iter([broker_summ_df.write_csv()]), media_type="application/csv", \
#                         headers={'Content-Disposition': f'attachment; filename="Broker Summary Report_{str(date_str)}.csv"'})


@router.get("/")
async def brokerage_summary_report(
    *,
    db: Session = Depends(deps.get_pms_db),
    from_date: date = Query(deps.get_current_date()),
    till_date: date = Query(deps.get_current_date())
) -> Any:
    """
    Get broker summary report.
    """
    date_str = till_date.strftime("%d-%m-%Y")

    brokerage_summ_query = text(f"""
                                SELECT a.brok_code, d.Brok_Name, c.BackOfficeCodeEquity, c.custbrokacno AS CPBO_Code, 'EQ' AS Equity, c.clientname, f.status_desc as 'Ac Type',
                                FORMAT(A.BILL_DATE, 'MMM-yyyy') as MTH, e.SchemeName, BILL_NO, CONVERT(VARCHAR,A.BILL_DATE,103) as date , 
                                b.ISINDemat, b.shortname, tran_type, deliv_qty, tran_rate as net_rate, Amount as Net_Amount, mark_rate, 
                                STT, c.state, c. from dtl_bill (Nolock) a, exchonline (Nolock) b, hdr_client (Nolock) c, HDR_Broker D, 
                                HDR_Scheme e, HDR_Client_Status f 
                                where a.scrip_code = b.scrip_key and a.client_code = c.client_code and a.brok_code = d.brok_code 
                                and c.SchemeCode=e.SchemeCode and c.status_code = f.status_code
                                AND bill_date between '{from_date}' and '{till_date}' 
                                and bill_no NOT like ('WITHDRAWAL%') 
                                AND bill_no NOT like ('OPENING%') 
                                AND bill_no NOT like ('DMERG%') 
                                AND bill_no NOT like ('BONUS%') 
                                AND bill_no NOT like ('SPLIT%') 
                                ORDER BY A.BILL_DATE, Backofficecodeequity;
                            """)
    
    
    brokerage_summ_df = pl.read_database(brokerage_summ_query, db)

    brokerage_summ_df = brokerage_summ_df.with_columns(
        pl.col("net_rate").cast(pl.Float64).round(4),
        pl.col("Net_Amount").cast(pl.Float64).round(4),
        pl.col("mark_rate").cast(pl.Float64).round(4),
        (pl.col("deliv_qty")*pl.col("mark_rate")).cast(pl.Float64).round(2).alias("Amount"),
        pl.col("state").str.strip_chars(),
        pl.col("country").str.strip_chars()
    ).with_columns(
        (pl.when(pl.col("tran_type") == "B")
        .then((pl.col("net_rate")-pl.col("mark_rate"))*pl.col("deliv_qty"))
        .otherwise((pl.col("mark_rate")-pl.col("net_rate"))*pl.col("deliv_qty")))
        .round(2).alias("Adulterate_Charges"),
        (pl.col("Amount")*(0.00325/100)).round(2).alias("Ex Trn Chrg"),
        (pl.col("Amount")*(0.0001/100)).round(2).alias("SEBI TOT"),
        pl.when(pl.col("tran_type") == "B")
        .then((pl.col("Amount")*(0.015/100))).otherwise(pl.lit(0.0))
        .round(2).alias("Stamp Duty"),
    ).with_columns(
        (pl.col("Adulterate_Charges") - pl.col("Stamp Duty")).round(2).alias("GST_Charges"),
    ).with_columns(
        (pl.col("GST_Charges")/1.18).round(2).alias("Total Charges")
    ).with_columns(
        (pl.col("Total Charges") - (pl.col("Ex Trn Chrg")+pl.col("SEBI TOT"))).round(2).alias("Brokerage"),
        (pl.col("Total Charges")*(18/100)).round(2).alias("Total GST"),
    )

    brokerage_summ_df = brokerage_summ_df.with_columns(
        pl.when(pl.col("state") == "Maharashtra").then(
            (pl.col("Total GST")/2)
        ).otherwise(
            pl.lit(0.0)
        ).cast(pl.Float64).round(2).alias("CGST @ 9%"),
        pl.when(pl.col("state") == "Maharashtra").then(
            (pl.col("Total GST")/2)
        ).otherwise(
            pl.lit(0.0)
        ).cast(pl.Float64).round(2).alias("SGST @ 9%"),
        pl.when(pl.col("state") == "Maharashtra").then(
            pl.lit(0.0)
        ).otherwise(
            pl.col("Total GST")
        ).cast(pl.Float64).round(2).alias("IGST @ 18%"),
    ).with_columns(
        pl.arange(1, brokerage_summ_df.height + 1).alias("Sr. No."),
        pl.col("Total Charges").alias("Taxable value of GST"),
        (pl.col("Total Charges")+pl.col("Total GST")).round(2).alias("Total AMT")
    ).select([
        "Sr. No.", "brok_code", "Brok_Name", "BackOfficeCodeEquity", "CPBO_Code", "Equity", "clientname", "Ac Type", "MTH", "SchemeName", "BILL_NO", "date", \
        "ISINDemat", "shortname", "tran_type", "deliv_qty", "mark_rate", "Amount", "net_rate", "Net_Amount", "Brokerage", "Ex Trn Chrg", \
        "SEBI TOT", "Total Charges", "Taxable value of GST", "Stamp Duty", "STT", "CGST @ 9%", "SGST @ 9%", "IGST @ 18%", \
        "Total AMT", "state", "country"
    ]).sort("BackOfficeCodeEquity")

    mf_brokerage_query = text(f"""
                                SELECT E.brok_code, E.Brok_Name, C.BackOfficeCodeEquity, C.custbrokacno AS CPBO_Code, 'MF' AS Equity, C.CLIENTNAME as clientname, f.status_desc as 'Ac Type', 
                                FORMAT(A.DATE, 'MMM-yyyy') as MTH, B.sch_name as SchemeName, BILL_NO, CONVERT(VARCHAR,A.DATE,103) as date , 
                                B.ISIN as ISINDemat, '' as shortname, A.type as tran_type, A.qty as deliv_qty, A.rate as net_rate, 
                                a.AMOUNT as Net_Amount, A.marketrate as mark_rate, c.state, c.country
                                from Mutual_Trans A 
                                INNER JOIN schemedata B ON B.mf_schcode = A.scheme_code 
                                INNER JOIN hdr_client (Nolock) C ON A.client_code = C.client_code 
                                INNER JOIN HDR_bill (Nolock) D ON A.REF_NO = D.Tranno 
                                INNER JOIN HDR_Broker E ON E.brok_code = d.brok_code 
                                INNER JOIN HDR_Client_Status f ON C.status_code =  f.status_code
                                WHERE A.DATE between '{from_date}' and '{till_date}'
                            """)
    
    mf_brokerage_df = pl.read_database(mf_brokerage_query, db)

    mf_brokerage_df= mf_brokerage_df.with_columns(
        pl.arange(1, mf_brokerage_df.height + 1).alias("Sr. No.")
    ).select([
        "Sr. No.", "brok_code", "Brok_Name", "BackOfficeCodeEquity", "CPBO_Code", "Equity", "clientname", "Ac Type", "MTH", "SchemeName", "BILL_NO", "date", \
        "ISINDemat", "tran_type", "deliv_qty", "mark_rate", "net_rate", "Net_Amount", "state", "country"
    ]).sort("BackOfficeCodeEquity")

    if brokerage_summ_df.is_empty() and mf_brokerage_df.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")
    
    # Create in-memory Excel file
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        if not brokerage_summ_df.is_empty():
            brokerage_summ_df_pd = brokerage_summ_df.to_pandas()
            brokerage_summ_df_pd.to_excel(writer, sheet_name='EQ', index=False)
        if not mf_brokerage_df.is_empty():
            mf_brokerage_df_pd = mf_brokerage_df.to_pandas()
            mf_brokerage_df_pd.to_excel(writer, sheet_name='MF', index=False)
    output.seek(0)

    headers = {'Content-Disposition': f'attachment; filename="Broker Summary Report_{str(date_str)}.xlsx"'}
    media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    return StreamingResponse(output, media_type=media_type, headers=headers)