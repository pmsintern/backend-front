from sqlalchemy import text
import pandas as pd

from app.db.session import mw_engine


def scheme_list_pas():
    scheme_ls_sql = text(f"select SchemeCode,SchemeName from HDR_Scheme order by SchemeName asc;")
    scheme_ls_df = pd.read_sql(scheme_ls_sql, mw_engine)
    scheme_list = scheme_ls_df.to_dict('list')["SchemeName"]
    scheme_list.insert(0, "All")
    return scheme_list
