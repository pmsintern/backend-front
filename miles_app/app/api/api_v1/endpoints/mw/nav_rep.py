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

@router.get("/nav_bal_rep")
async def nav_bal_rep(
    *,
    db: Session = Depends(deps.get_mw_db),
    to_date: date = Query(deps.get_current_date())
) -> Any:
    nav_bal_sql = text(f"""
                            select A.BackOfficeCodeEquity, A.client_code, custbrokacno, nseparticipantcode, pan_no, ClientName, 
                            E.SchemeName AS SchemeCodename , ('"' + C.DP_ID + C.accountNo) AS DP_ID, Active, 
                            FORMAT(Activedate, 'dd-MM-yyyy') AS Activedate, a.Omnibus AS P_NP, 
                            FORMAT(D.NavAsOn, 'dd-MM-yyyy') AS NavAsOn, (isnull(D.Nav,0)) as CurrentNav, (isnull(CASE WHEN D.BrokerBalance > 0 THEN 0 ELSE 
                            D.BrokerBalance END,0)) as BrokerBalance, (isnull(D.BankBalance, 0)) as BankBalance from HDR_Client A 
                            INNER JOIN HDR_client_Activate B on A.client_code = B.client_code 
                            INNER JOIN HDR_Scheme E on A.SchemeCode=E.SchemeCode 
                            LEFT JOIN HDR_DPMast C ON A.client_code = C.client_code 
                            INNER JOIN hist_clientnav (nolock) D on D.ClientCode = A.client_code 
                            WHERE A.SubBrokerCode IS NOT NULL AND DefaultAC = 'Y' AND D.navason = '{to_date}' AND
                                (
                                    (A.active = 'A')                                 -- Scenario 1
                                    OR
                                    (A.active = 'C' AND B.date >= '2025-01-01')      -- Scenario 2
                                )
                            ORDER BY SCHEMECODENAME, CLIENTNAME, P_NP
                        """)
    nav_bal_df = pl.read_database(nav_bal_sql, db)

    # print(nav_bal_df.head(5))
    if nav_bal_df.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([nav_bal_df.write_csv()]), media_type="application/csv", \
                            headers={'Content-Disposition': f'attachment; filename="NAV and CASH Balance(PAS){to_date}.csv"'})


@router.get("/daily_client_nav")
async def daily_client_nav(
    *,
    db: Session = Depends(deps.get_mw_db),
    from_date: date = Query(deps.get_current_date())
) -> Any:
    daily_nav_sql = text(f"""
                            Select BackOfficeCodeEquity AS BOCODE, nseparticipantcode AS CPCODE, custbrokacno AS CUSTODYCODE, 
                            A.client_code, pan_no AS PAN, ClientName, D.SchemeName AS SchemeName, Active, 
                            FORMAT(Activedate, 'dd-MM-yyyy') AS Activedate, City, E.Status_desc, 
                            FORMAT(c.navason, 'dd-MM-yyyy') AS NAV_DATE, c.Nav AS NAV_VALUE from HDR_Client A 
                            Left join HDR_Scheme D on A.SchemeCode=D.SchemeCode 
                            Inner JOIN [HDR_Client_Status] E on A.status_code = E.status_code 
                            Inner JOIN hist_clientnav (nolock) C on A.Client_Code= C.clientcode 
                            where SubBrokerCode IS NOT NULL and SchemeName not like 'ZZ%' AND 
                            c.navason >= '{from_date}' AND C.NAV > 10.00 
                            ORDER BY SCHEMENAME, ClientName ASC;
                        """)
    daily_nav_df = pl.read_database(daily_nav_sql, db)

    # print(daily_nav_df.head(5))
    if daily_nav_df.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([daily_nav_df.write_csv()]), media_type="application/csv", \
                            headers={'Content-Disposition': 'attachment; filename="Daily Client NAV(PAS).csv"'})