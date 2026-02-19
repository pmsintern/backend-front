from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder

# from app import crud, models, schemas
from app.api import deps
from app.db.session import pms_engine
import pandas as pd


router = APIRouter()

@router.get("/")
async def scheme_list(
    *,
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    scheme_ls_sql = text(f"select TOP ({limit}) SchemeCode,SchemeName from HDR_Scheme where SchemeCode >= {skip} order by SchemeCode asc;")
    scheme_ls_df = pd.read_sql(scheme_ls_sql, pms_engine)
    scheme_list_dict = scheme_ls_df.to_dict('index')
    scheme_list = (scheme_list_dict[i] for i in scheme_list_dict)
    # print(scheme_list)
    return scheme_list