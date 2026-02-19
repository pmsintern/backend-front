from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder

# from app import crud, models, schemas
from app.api import deps
import polars as pl
from fastapi.responses import StreamingResponse
from datetime import date


router = APIRouter()

@router.get("/format2")
async def financial_statement_format2(
    *,
    db: Session = Depends(deps.get_pms_db),
    # bo_code: str = '',
    till_date: date = Query(deps.get_current_date())
) -> Any:
    """
    Get financial statement.
    """
    file_date = till_date
    client_code = '0'
    # if bo_code:
    #     client_code_sql = text(f"select client_code from HDR_Client where BackOfficeCodeEquity like '{bo_code}%';")
    #     client_code = pl.read_database(client_code_sql, db)["client_code"][0]

    keep_values = [
        "Closing balance of AUM as on",
        "Payable to Broker",
        "Fees Payable",
        "Investment in Shares (at cost)",
        "Investment in Mutual Fund (at cost)",
        "Equity",
        "Balanced",
        "Debt",
        "Alternate",
        "Commodities",
        "Liquid",
        "Investments in Direct Debt (at cost)",
        "Investments in Alternate Assets (at cost)",
        "Investments In Fixed Deposits (at cost)",
        "Bank",
        "Dividend Receivable",
        "Interest Receivable",
        "Tax Deducted at Source",
        "Receivable from Broker",
        "Pending Switch Transaction",
        "Current Assets"
    ]
    financial_statement_sql = text(f"exec pms_finstat_balsheet_format2; 1 '{client_code}','{till_date}','sa',0;")

    financial_statement_df = pl.read_database(financial_statement_sql, db).rename(
        {'clientcode':"client_code"}
    ).select(["client_code", "liabdesc", "liabamt2"]).with_columns(
        pl.col("client_code").cast(pl.String).alias("client_code"),
        pl.col("liabdesc").str.strip_chars().alias("liabdesc")
    )

    # print(financial_statement_df)

    fees_payable_df = financial_statement_df.filter(
        pl.col("liabdesc").is_in([keep_values[2]])
    ).select(["client_code", "liabamt2"])

    liabilities_df = financial_statement_df.filter(
        pl.col("liabdesc").is_in(keep_values[:3])
    ).group_by(pl.col("client_code")).agg(
        pl.col("liabamt2").sum().alias("Liabilities")
    )

    assets_df = financial_statement_df.filter(
        pl.col("liabdesc").is_in(keep_values[3:])
    ).group_by(pl.col("client_code")).agg(
        pl.col("liabamt2").sum().alias("Assets")
    )

    ass_liab_df = assets_df.join(liabilities_df, on="client_code", how="full", coalesce=True).with_columns(
        (pl.col("Assets") - pl.col("Liabilities")).alias("Ass - Lib")
    )

    ass_liab_df = ass_liab_df.join(fees_payable_df, on="client_code", how="left", coalesce=True).with_columns(
        pl.col("liabamt2").cast(pl.Float64).fill_null(0.0).alias("liabamt2")
    ).with_columns(pl.col("liabamt2").cast(pl.Decimal(18, 2)))

    financial_statement_df = ass_liab_df.with_columns(
        pl.when(pl.col("Ass - Lib") < (-1.1)).then(
            (pl.col("Liabilities") - pl.col("liabamt2"))
        ).otherwise(pl.col("Liabilities")).alias("Liabilities"),
        pl.when(pl.col("Ass - Lib") < (-1.1)).then(
            (pl.col("Assets") + pl.col("liabamt2"))
        ).otherwise(pl.col("Assets")).alias("Assets"),
    ).with_columns(
        (pl.col("Assets") - pl.col("Liabilities")).alias("Diff. (Ass - Lib)")
    ).drop(["Ass - Lib", "liabamt2"])

    balancesheet_sql = text(f"""
                            SELECT BackOfficeCodeEquity, nseparticipantcode, custbrokacno, A.client_code, pan_no, ClientName,
                            B.SchemeName AS SchemeCodename, Active, Activedate, city, C.Status_desc, email
                            FROM HDR_Client A
                            LEFT JOIN HDR_Scheme B ON A.SchemeCode=B.SchemeCode  
                            INNER JOIN HDR_Client_Status C ON A.status_code = C.status_code 
                            WHERE A.SubBrokerCode IS NOT NULL AND ACTIVE = 'A' 
                            ORDER BY SCHEMECODENAME, ACTIVEDATE ASC
                        """)
    
    balancesheet_df = pl.read_database(balancesheet_sql, db).with_columns(
        pl.col("client_code").cast(pl.String).alias("client_code")   
    )

    # print(">>>>>>",balancesheet_df)
    # print("----->",financial_statement_df)

    result = balancesheet_df.join(financial_statement_df, on="client_code", how="left", coalesce=True)
    # if client_code == '0':
    #     print("if")
    #     result = balancesheet_df.join(financial_statement_df, on="client_code", how="left", coalesce=True)
    # else:
    #     print("else")
    #     result = financial_statement_df.join(balancesheet_df, on="client_code", how="left", coalesce=True)
    #     result = result.select([
    #         "BackOfficeCodeEquity","nseparticipantcode","custbrokacno","client_code","pan_no","ClientName",
    #         "SchemeCodename","Active","Activedate","city","Status_desc","email","Assets","Liabilities"
    #     ])

    # print(result)

    if result.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([result.write_csv()]), media_type="application/csv", \
                        headers={'Content-Disposition': f'attachment; filename="Financial Statement Format II {str(file_date)}.csv"'})