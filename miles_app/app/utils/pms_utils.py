from typing import List
from sqlalchemy import text
import pandas as pd
import polars as pl
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.db.session import pms_engine


def scheme_list_pms():
    scheme_ls_sql = text(f"select SchemeCode,SchemeName from HDR_Scheme order by SchemeName asc;")
    scheme_ls_df = pd.read_sql(scheme_ls_sql, pms_engine)
    scheme_list = scheme_ls_df.to_dict('list')["SchemeName"]
    scheme_list.insert(0, "All")
    return scheme_list


def periodic_performance_report(
    db: Session,
    from_date: date | None = None,
    to_date: date = date.today(),
    period_in_days: int = 30,
    col_name: List[str] = ["1MthClnt", "1MthSchm", "1MthBmark"]
):
    if not from_date:
        from_date = to_date - timedelta(days= period_in_days)
    periodic_performance_query = text(f"""SET NOCOUNT ON; exec DBO.Pms_Mis145_PortfolioSnapshot;1 'C',0,0,0,'A','{from_date}','{to_date}','SA','Y','L'""")
    periodic_performance_df = pl.read_database(periodic_performance_query, db)
    periodic_return_df = periodic_performance_df.with_columns(
        pl.col("client_code").cast(pl.Int64),
        pl.col("PeriodRet").alias(col_name[0]),
        pl.col("PeriodRetSch").alias(col_name[1]),
        pl.col("PeriodBen").alias(col_name[2])
    ).select([
        "client_code", col_name[0], col_name[1], col_name[2]
    ])
    
    return periodic_return_df
