from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder

# from app import crud, models, schemas
from app.api import deps
from enum import Enum
from app.db.session import mw_engine
from app.utils.pas_utils import scheme_list_pas
import pandas as pd
from fastapi.responses import StreamingResponse
from datetime import date


router = APIRouter()

class AccType(str, Enum):
    account = "Account"
    family = "Family"

class AccStatus(str, Enum):
    yes = "Yes"
    no = "No"


@router.get("/")
async def holding_rep(
    *,
    db: Session = Depends(deps.get_db),
    acc_type: AccType = AccType.account,
    client_code: str = '',
    closed: AccStatus = AccStatus.no,
    scheme: str  = Query("1 Alpha Invest", enum=scheme_list_pas()),
    to_date: date = Query(deps.get_current_date())
) -> Any:
    acc_dict = {'Account': "C",'Family': "F"}
    status_dict = {'Yes': "Y", 'No': "N"}
    if scheme == 'All':
        scheme_code = 0
    else:
        scheme_code_sql = text(f"select SchemeCode from HDR_Scheme where SchemeName = '{scheme}';")
        with mw_engine.connect() as conn:
            scheme_code = conn.execute(scheme_code_sql).fetchone()[0]
    if client_code:
        print("inside client code if")
        client_code_sql = text(f"select client_code from HDR_Client where BackOfficeCodeEquity like '{client_code}%';")
        with mw_engine.connect() as conn:
            client_code = conn.execute(client_code_sql).fetchone()[0]
    else:
        client_code = '0'
    print(acc_dict[acc_type.value],status_dict[closed.value],scheme_code,client_code)
    holding_sql = text(f"SET NOCOUNT ON; EXEC DBO.PMS_MIS145_HOLDSTATEMENT_NEW;1 '{acc_dict[acc_type.value]}','{client_code}','{to_date}','SA','{status_dict[closed.value]}','{scheme_code}','A';")
    house_cd_sql = text("select scrip_key,House_Code,ISINDemat from exchonline")
    # print("ye lavde mw",holding_sql)
    holding_df = pd.read_sql(holding_sql, mw_engine)
    query_df = holding_df[['schemename','fam_code','backofficecodeequity','clientname','commonscripcode','shortname','Sector',\
                             'bse_currprice','qty','avgcost','cost','mktvalue','unreal','mreturn','date','title']]
    house_cd_df = pd.read_sql(house_cd_sql, mw_engine)
    house_cd_df['scrip_key']=house_cd_df["scrip_key"].astype(int)
    house_cd_df['scrip_key']=house_cd_df["scrip_key"].astype(str)
    holding_df = pd.merge(query_df, house_cd_df, left_on='commonscripcode', right_on='scrip_key', how='left')
    holding_df.fillna(0.0, inplace=True)
    holding_df.drop(['scrip_key'], axis=1, inplace=True)
    holding_df["House_Code"]= holding_df["House_Code"].astype(int)
    holding_df["House_Code"]= holding_df["House_Code"].astype(str)
    holding_df.loc[holding_df['House_Code'] == '1', 'House_Code'] = "Large Cap"
    holding_df.loc[holding_df['House_Code'] == '2', 'House_Code'] = "Mid Cap"
    holding_df.loc[holding_df['House_Code'] == '3', 'House_Code'] = "Small Cap"
    holding_df.loc[holding_df['House_Code'] == '0', 'House_Code'] = "Others"

    # print(holding_df.head(5))
    if holding_df.empty:
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([holding_df.to_csv(index=False)]), media_type="application/csv", \
                            headers={'Content-Disposition': 'attachment; filename="Holdings Report(PAS).csv"'})
