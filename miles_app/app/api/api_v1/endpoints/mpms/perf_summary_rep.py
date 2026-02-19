from typing import Any
import polars as pl
from datetime import date

from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder

# from app import crud, models, schemas
from app.api import deps
from app.utils.pms_utils import periodic_performance_report
from app.utils.pms_utils import scheme_list_pms


router = APIRouter()

@router.get("/")
async def perf_summary_rep(
    db: Session = Depends(deps.get_pms_db),
    from_date: date = Query(deps.get_current_date()),
    to_date: date = Query(deps.get_current_date())
) -> Any:
    client_list_sql = text(f"""
                            SELECT DISTINCT 
                            A.client_code, a.backofficecodeequity, a.clientName, a.activedate, a.Active, d.schemename,     
                            CASE When A.Poolaccount = 1 THEN 'P'  
                            ELSE    
                            CASE WHEN A.Poolaccount = 0 THEN 'NP'  
                            ELSE 'other' END END  AS PoolNonPool  
                            from Hdr_client A    
                            Left join HDR_Scheme D on A.SchemeCode=D.SchemeCode      
                            WHERE  A.SubBrokerCode IS NOT NULL and A.active = 'A';
                        """)
    
    client_list_df = pl.read_database(client_list_sql, db)
    client_list_df = client_list_df.with_columns(
        pl.col("client_code").cast(pl.Int64),
        pl.col("activedate").dt.strftime("%d-%m-%Y")
    )

    performance_1month_df = periodic_performance_report(db= db, to_date= to_date)
    performance_3month_df = periodic_performance_report(db= db, to_date= to_date, period_in_days= 90, col_name= ["3MthClnt", "3MthSchm", "3MthBmark"])
    performance_6month_df = periodic_performance_report(db= db, to_date= to_date, period_in_days= 180, col_name= ["6MthClnt", "6MthSchm", "6MthBmark"])
    performance_9month_df = periodic_performance_report(db= db, to_date= to_date, period_in_days= 270, col_name= ["9MthClnt", "9MthSchm", "9MthBmark"])
    performance_2year_df = periodic_performance_report(db= db, to_date= to_date, period_in_days= 730, col_name= ["2YrClnt", "2YrSchm", "2YrBmark"])
    performance_4year_df = periodic_performance_report(db= db, to_date= to_date, period_in_days= 1460, col_name= ["4YrClnt", "4YrSchm", "4YrBmark"])

    current_mth = to_date.month
    if current_mth >= 4:
        fin_yr = to_date.year
        print("same year: ", fin_yr)
    else:
        fin_yr = to_date.year - 1
        print("previous year: ", fin_yr)
    fy_start_date = date(fin_yr, 4, 1)
    print("fy_start_date: ",fy_start_date)
    performance_fy_df = periodic_performance_report(db= db, to_date= to_date, from_date= fy_start_date, col_name= ["FinYrClnt", "FinYrSchm", "FinYrBmark"])

    cal_start_date = date(to_date.year, 1, 1)
    print("cal_start_date: ",cal_start_date)
    performance_cal_df = periodic_performance_report(db= db, to_date= to_date, from_date= cal_start_date, col_name= ["CalYrClnt", "CalYrSchm", "CalYrBmark"])

    pms_rol_ret_sql = text(f"""SET NOCOUNT ON; exec DBO.Pms_Mis145_PortfolioSnapshot;1 'C',0,0,0,'A','{from_date}','{to_date}','SA','Y','L'""")
    pms_rol_ret_df = pl.read_database(pms_rol_ret_sql, db)

    pms_rol_ret_df = pms_rol_ret_df.with_columns(
        pl.col("client_code").cast(pl.Int64),
        pl.col("EndNav").alias("NAV"),
        (pl.col("EndNav")/10000000).cast(pl.Float64).round(2).alias("NAV Crs"),
        pl.col("SinInceRet").alias("SIClnt"),pl.col("PeriodRet").alias("PerdRetClnt"),pl.col("Last1YrRet").alias("1YrClnt"),
        pl.col("Last3YrRet").alias("3YrClnt"),pl.col("Last5YrRet").alias("5YrClnt"),pl.col("Last10YrRet").alias("10YrClnt"),
        pl.col("SinInceRetSch").alias("SISchm"),pl.col("PeriodRetSch").alias("PerdRetSchm"),pl.col("Last1YrRetSch").alias("1YrSchm"),
        pl.col("Last3YrRetSch").alias("3YrSchm"),pl.col("Last5YrRetSch").alias("5YrSchm"),pl.col("Last10YrRetSch").alias("10YrSchm"),
        pl.col("SinInceBen").alias("SIBmark"),pl.col("PeriodBen").alias("PeriodBMark"),pl.col("Last1YrTWRR").alias("1YrBmark"),
        pl.col("Last3YrsTWRR").alias("3YrBmark"),pl.col("Last5YrsTWRR").alias("5YrBmark"),pl.col("Last10YrsTWRR").alias("10YrBmark"),
        pl.col("SchemeStartDt").dt.strftime("%d-%m-%Y")
    )

    pms_rol_ret_df = pms_rol_ret_df.join(performance_1month_df, on="client_code", how="inner")
    pms_rol_ret_df = pms_rol_ret_df.join(performance_3month_df, on="client_code", how="inner")
    pms_rol_ret_df = pms_rol_ret_df.join(performance_6month_df, on="client_code", how="inner")
    pms_rol_ret_df = pms_rol_ret_df.join(performance_9month_df, on="client_code", how="inner")
    pms_rol_ret_df = pms_rol_ret_df.join(performance_2year_df, on="client_code", how="inner")
    pms_rol_ret_df = pms_rol_ret_df.join(performance_4year_df, on="client_code", how="inner")
    pms_rol_ret_df = pms_rol_ret_df.join(performance_fy_df, on="client_code", how="inner")
    pms_rol_ret_df = pms_rol_ret_df.join(performance_cal_df, on="client_code", how="inner")

    pms_rol_ret_df = pms_rol_ret_df.select([
        "client_code", "NAV", "NAV Crs", "SIClnt", "PerdRetClnt", "1MthClnt", "3MthClnt", "6MthClnt", "9MthClnt", "1YrClnt",
        "2YrClnt", "3YrClnt", "4YrClnt", "5YrClnt", "10YrClnt", "FinYrClnt", "CalYrClnt", "SISchm", "PerdRetSchm", "1MthSchm",
        "3MthSchm", "6MthSchm", "9MthSchm", "1YrSchm", "2YrSchm", "3YrSchm", "4YrSchm", "5YrSchm", "10YrSchm", "FinYrSchm",
        "CalYrSchm", "SIBmark", "PeriodBMark", "1MthBmark", "3MthBmark", "6MthBmark", "9MthBmark", "1YrBmark", "2YrBmark",
        "3YrBmark", "4YrBmark", "5YrBmark", "10YrBmark", "FinYrBmark", "CalYrBmark", "SchemeStartDt"
    ])

    result = client_list_df.join(pms_rol_ret_df, on="client_code", how="inner").sort(
        ["schemename", "activedate"],
        descending=[False, True]
    )

    # print(nav_bal_df.head(5))
    if result.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([result.write_csv()]), media_type="application/csv", \
                            headers={'Content-Disposition': 'attachment; filename="Perfomance Summary(PMS).csv"'})


@router.get("/format1")
async def perf_summary_fmt1(
    *,
    db: Session = Depends(deps.get_pms_db),
    scheme: str  = Query("DRChoksey Alpha Invest", enum=scheme_list_pms()),
    from_date: date = Query(deps.get_current_date()),
    to_date: date = Query(deps.get_current_date())
) -> Any:
    if scheme != 'All':
        scheme_code_sql = text(f"select SchemeCode from HDR_Scheme where SchemeName = '{scheme}';")
        scheme_code = pl.read_database(scheme_code_sql, db)["SchemeCode"][0]
    else:
        scheme_code = 0
    perf_summary_fmt1_sql = text(f"EXEC pms_get_pmsperformance_Alchemy_mot; 1 '{to_date}',0,'{scheme_code}','A',0,0,0,'D',0,0,'D','{from_date}','sa','I','C',0,0")

    perf_summary_fmt1_df = pl.read_database(perf_summary_fmt1_sql, db)

    perf_summary_fmt1_df = perf_summary_fmt1_df.select(
        ['displayname','navason','nav','totalcorpus','factoredcontribution','navrate','indexvalue','opennavrate',
         'chngcorpus', 'amt', 'amt2'
        ]
    ).with_columns(
        pl.col("navason").dt.date(),
        pl.col("nav").cast(pl.Float64).round(4),
        pl.col("totalcorpus").cast(pl.Float64).round(4),
        pl.col("factoredcontribution").cast(pl.Float64).round(4),
        pl.col("navrate").cast(pl.Float32).round(4),
        pl.col("indexvalue").cast(pl.Float32).round(4),
        pl.col("opennavrate").cast(pl.Float32).round(4),
        pl.col("chngcorpus").cast(pl.Float32).round(2),
        pl.col("amt").cast(pl.Float32).round(4),
        pl.col("amt2").cast(pl.Float32).round(4)
    ).rename({'displayname': "Displayname", 'factoredcontribution': "Factoredcontribution",
              'indexvalue': "Index value"})

    # print(perf_summary_fmt1_df)

    if perf_summary_fmt1_df.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([perf_summary_fmt1_df.write_csv()]), media_type="application/csv", \
                            headers={'Content-Disposition': 'attachment; filename="Perfomance Summary Format I (PMS).csv"'})
