import pandas as pd
from typing import Any, List
import os, sys
from datetime import date

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder
from fastapi.responses import FileResponse

# from app import crud, models, schemas
from app.api import deps
from app.core.config import settings, BASE_DIR
from app.db.session import mw_engine


router = APIRouter()

@router.get("/")
def portfolio_rev(
    *,
    db: Session = Depends(deps.get_db),
    boc_code: str,
    from_date: date = None,
    to_date: date = Query(deps.get_current_date())
) -> Any:
    headers = {'Content-Disposition': 'attachment; filename="Client Portfolio Rev(PAS).xlsx"'}
    media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    file_path = os.path.join(BASE_DIR,"app","files","MW_Portfolio_rev.xlsx")
    err_file_path = os.path.join(BASE_DIR,"app","files","MW_Portfolio_err.xlsx")
    pd.options.mode.chained_assignment = None
    ##### Portfolio summery
    HDR_client_sql = text(f"""select Backofficecodeequity, client_code, ClientName, activedate from HDR_Client 
                            where Backofficecodeequity = '{boc_code}';""")
    HDR_client_df = pd.read_sql(HDR_client_sql, mw_engine)
    if HDR_client_df.empty:
        raise HTTPException(status_code=404, detail="Not found")
    try:
        client_code = int(HDR_client_df['client_code'][0])
        if from_date == None:
            from_date = HDR_client_df['activedate'][0]
        afiw_from_date = from_date.replace(day = from_date.day + 1)

        pr_br_sql = text(f"exec Pms_Mis145_PortfolioSnapshot;1 'C','{client_code}',0,0,'A','{from_date}','{to_date}','sa            ','N','L';")
        hist_client_nav_sql = text(f"Select ClientCode, NavAsOn, Nav, UpdatedOnWeb from [MWIntegra_Live].[dbo].[Hist_ClientNav] where ClientCode = '{client_code}' and NavAsOn between '{from_date}' and '{to_date}' order by NavAsOn desc;")
        afiw_sql = text(f"SELECT ClientCode, Amount, VoucherDate, DrCr FROM [MWIntegra_Live].[dbo].[Trn_Ledger] where ClientCode = '{client_code}' and AccountCode in ('264','9953','9125');")
        trn_ledger_sql =text(f"SELECT ClientCode, Amount, VoucherDate FROM Trn_Ledger where ClientCode = '{client_code}' and AccountCode in ('298','213') and DrCR = 'C' ;")

        pr_br_df = pd.read_sql(pr_br_sql, mw_engine)
        hist_client_nav_df = pd.read_sql(hist_client_nav_sql, mw_engine)
        afiw_df = pd.read_sql(afiw_sql, mw_engine)
        afiw_df = afiw_df.loc[(afiw_df['VoucherDate'] > afiw_from_date)]

        trn_ledger_df = pd.read_sql(trn_ledger_sql, mw_engine)

        portfolio_ret = 0
        benchmark_ret = 0
        if not pr_br_df.empty:
            portfolio_ret = pr_br_df['Portfolio_SinceIncp'][0] * 100
            benchmark_ret = pr_br_df['XIRR_Index_SI'][0] * 100
        open_val_SI = 0
        close_val_SI = 0
        if not hist_client_nav_df.empty:
            open_val_SI = hist_client_nav_df['Nav'].tail(1).values.tolist()[0]
            close_val_SI = hist_client_nav_df['Nav'][0]
        afiw = 0
        if not afiw_df.empty:
            afiw_cr = afiw_df.loc[(afiw_df['DrCr'] == 'C')]['Amount'].sum()
            afiw_dr = afiw_df.loc[(afiw_df['DrCr'] == 'D')]['Amount'].sum()
            afiw = abs(afiw_cr) - afiw_dr
            print(f"{afiw} = {abs(afiw_cr)} - {afiw_dr}")
        total_inv = open_val_SI + afiw
        ret_rs = close_val_SI - total_inv
        dividend_SI = abs(trn_ledger_df['Amount'].sum())
        portfolio_data_SI = [['Since Inception',portfolio_ret,benchmark_ret,open_val_SI,afiw,total_inv,close_val_SI,ret_rs,\
                             dividend_SI]]
        portfolio_df_col = ['Particular','Portfolio Returns','Benchmark Returns','Opening Value',\
                            'Additional Fund Invested / Withdrawn','Total Investment','Closing Value','Returns(Rs.)',\
                            'Dividend Earned']
        portfolio_df = pd.DataFrame(portfolio_data_SI,columns=portfolio_df_col)

        ##### Report start date
        fy_start_date = from_date

        ##### FY's year to year end date
        threshold_fy_ed_date = from_date.replace(year= from_date.year, month = 3, day = 31)
        if from_date < threshold_fy_ed_date:
            fy_end_date = threshold_fy_ed_date
        else:
            fy_end_date = from_date.replace(year= from_date.year + 1, month = 3, day = 31)

        ##### Report end date
        threshold_fy_f_date = to_date.replace(year= from_date.year, month = 3, day = 31)
        if to_date < threshold_fy_f_date:
            f_end_date = threshold_fy_f_date
        else:
            f_end_date = to_date.replace(year= to_date.year + 1, month = 3, day = 31)


        # print(from_date, to_date)
        # print(fy_start_date, fy_end_date, f_end_date)
        fy_dict = {'Particular':[],'Portfolio Returns':[],'Benchmark Returns':[],'Opening Value':[],\
                    'Additional Fund Invested / Withdrawn':[],'Total Investment':[],'Closing Value':[],'Returns(Rs.)':[],\
                    'Dividend Earned':[]}
        while fy_end_date.date() <= f_end_date:
            print(fy_start_date)
            print(fy_end_date)
            fy_portfolio_ret = 0
            fy_benchmark_ret = 0
            fy_pr_br_sql = text(f"exec Pms_Mis145_PortfolioSnapshot;1 'C','{client_code}',0,0,'A','{from_date}','{to_date}','sa            ','N','L';")
            fy_pr_br_df = pd.read_sql(fy_pr_br_sql, mw_engine)
            # print(fy_pr_br_df)
            if not fy_pr_br_df.empty:
                fy_portfolio_ret = fy_pr_br_df['Portfolio_SinceIncp'][0] * 100
                fy_benchmark_ret = fy_pr_br_df['XIRR_Index_SI'][0] * 100
                
            fy_hist_client_nav_df = hist_client_nav_df.loc[(hist_client_nav_df['NavAsOn'] >= fy_start_date) & (hist_client_nav_df['NavAsOn'] <= fy_end_date)]
            # print(fy_hist_client_nav_df)
            fy_open_val_SI = 0
            fy_close_val_SI = 0
            if not fy_hist_client_nav_df.empty:
                fy_open_val_SI = fy_hist_client_nav_df['Nav'].tail(1).values.tolist()[0]
                fy_close_val_SI = fy_hist_client_nav_df['Nav'].head(1).values.tolist()[0]

            fy_afiw_df = afiw_df.loc[(afiw_df['VoucherDate'] > fy_start_date) & (afiw_df['VoucherDate'] <= fy_end_date)]
            # print(fy_afiw_df)
            fy_afiw = 0
            if not fy_afiw_df.empty:
                fy_afiw_cr = fy_afiw_df.loc[(fy_afiw_df['DrCr'] == 'C')]['Amount'].sum()
                fy_afiw_dr = fy_afiw_df.loc[(fy_afiw_df['DrCr'] == 'D')]['Amount'].sum()
                fy_afiw = abs(fy_afiw_cr) - fy_afiw_dr
                print(f"{fy_afiw} = {abs(fy_afiw_cr)} - {fy_afiw_dr}")
            fy_total_inv = fy_open_val_SI + fy_afiw
            fy_ret_rs = fy_close_val_SI - fy_total_inv
            fy_dividend_SI_df = trn_ledger_df.loc[(trn_ledger_df['VoucherDate'] > fy_start_date) & (trn_ledger_df['VoucherDate'] <= fy_end_date)]
            fy_dividend_SI = 0
            if not fy_dividend_SI_df.empty:
                fy_dividend_SI = abs(fy_dividend_SI_df['Amount'].sum())

            fy_dict['Particular'].append(f"FY {str(fy_end_date.replace(year= fy_end_date.year -1))[2:4]} - {str(fy_end_date)[2:4]}")
            fy_dict['Portfolio Returns'].append(fy_portfolio_ret)
            fy_dict['Benchmark Returns'].append(fy_benchmark_ret)
            fy_dict['Opening Value'].append(fy_open_val_SI)
            fy_dict['Additional Fund Invested / Withdrawn'].append(fy_afiw)
            fy_dict['Total Investment'].append(fy_total_inv)
            fy_dict['Closing Value'].append(fy_close_val_SI)
            fy_dict['Returns(Rs.)'].append(fy_ret_rs)
            fy_dict['Dividend Earned'].append(fy_dividend_SI)

            fy_start_date = fy_end_date.replace(month = 4, day = 1)
            fy_end_date = fy_end_date.replace(year= fy_end_date.year + 1)

        portfolio_df = pd.concat([portfolio_df,pd.DataFrame(fy_dict)], ignore_index=True)
        # print(portfolio_df)

        ##### Holding Report
        hold_stmt_sql = text(f"SET NOCOUNT ON; EXEC DBO.PMS_MIS145_HOLDSTATEMENT_NEW;1 'C',{client_code},'{str(to_date)}','SA',0,0,'A';")
        house_cd_sql = text("select scrip_key,House_Code from exchonline")
        query_df = pd.read_sql(hold_stmt_sql, mw_engine)
        house_cd_df = pd.read_sql(house_cd_sql, mw_engine)
        # print(query_df)
        # print(house_cd_df)
        if not house_cd_df.empty:
            house_cd_df['scrip_key']=house_cd_df["scrip_key"].astype(int)
            house_cd_df['scrip_key']=house_cd_df["scrip_key"].astype(str)
        query_df = pd.merge(query_df, house_cd_df, left_on='commonscripcode', right_on='scrip_key', how='left')
        query_df.fillna(0.0, inplace=True)
        # print(query_df[['commonscripcode','title','scrip_key','House_Code']])
        scrip_df = pd.DataFrame()
        sector_df = pd.DataFrame()
        particulars_df= pd.DataFrame()
        market_cap_df= pd.DataFrame()
        if not query_df.empty:
            # print(query_df)
            ##### Scrip wise
            scrip_df = query_df[['shortname','qty','cost','bse_currprice','mktvalue','unreal','mreturn','Sector','title']]
            scrip_df['mreturn'] = scrip_df['mreturn'].round(2)
            scrip_df.columns = ['Scrip Name','Qty','Cost(Rs)','CMP(Rs)','Market Value(Rs)','Profit/Loss(Rs)','Holding(%)','Sector','title']
            ##### Scrip wise
            sector_df = scrip_df[['Sector','Market Value(Rs)','Holding(%)']]
            sector_df.columns = ['Sector','Portfolio Value','Weight']
            sector_df = sector_df.groupby('Sector').sum().reset_index()
            ##### Particulars wise
            particulars_df = scrip_df[['title','Market Value(Rs)','Holding(%)']]
            particulars_df.columns = ['Particulars','Amount','Weight']
            particulars_df = particulars_df.groupby('Particulars').sum().reset_index()
            ##### Market cap
            # print(query_df['House_Code'].isnull().any())
            if not query_df['House_Code'].isnull().all():
                query_df["House_Code"]= query_df["House_Code"].astype(int)
                query_df["House_Code"]= query_df["House_Code"].astype(str)
                query_df.loc[query_df['House_Code'] == '1', 'House_Code'] = "Large Cap"
                query_df.loc[query_df['House_Code'] == '2', 'House_Code'] = "Mid Cap"
                query_df.loc[query_df['House_Code'] == '3', 'House_Code'] = "Small Cap"
                query_df.loc[query_df['House_Code'] == '0', 'House_Code'] = "Others"
                market_cap_df = query_df[['House_Code','mktvalue']]
                market_cap_df['mreturn'] = query_df['mreturn'].round(2)
                market_cap_df.columns = ['Market Cap','Value','Weight']
                # print(market_cap_df)
                market_cap_df = market_cap_df.groupby('Market Cap').sum().reset_index()
                market_cap_df.loc[len(market_cap_df.index)] = ['TOTAL',market_cap_df['Value'].sum(),market_cap_df['Weight'].sum()]

            scrip_df.loc[len(scrip_df.index)] = ['TOTAL','','','',scrip_df['Market Value(Rs)'].sum(), scrip_df['Profit/Loss(Rs)'].sum(),'','','']
            sector_df.loc[len(sector_df.index)] = ['TOTAL',sector_df['Portfolio Value'].sum(),sector_df['Weight'].sum()]
            particulars_df.loc[len(particulars_df.index)] = ['TOTAL',particulars_df['Amount'].sum(),particulars_df['Weight'].sum()]
            # print(scrip_df)
            # print(sector_df)
            # print(particulars_df)
            # print(market_cap_df)

        with pd.ExcelWriter(file_path) as writer:
            portfolio_df.to_excel(writer, sheet_name="Portfolio", index=False)
            scrip_df.to_excel(writer, sheet_name="Holding scripwise", index=False)
            sector_df.to_excel(writer, sheet_name="sectorwise", index=False)
            particulars_df.to_excel(writer, sheet_name="particularswise", index=False)
            market_cap_df.to_excel(writer, sheet_name="Market Cap", index=False)

    except Exception as e:
        exception_template = f'''Traceback {type(e).__name__}: {e}, File {__file__}, Error on line {sys.exc_info()[-1].tb_lineno}'''
        query_df = pd.DataFrame([[exception_template]], columns=['ERROR'])
        with pd.ExcelWriter(err_file_path) as writer:
            query_df.to_excel(writer, sheet_name="ERROR", index=False)
        print(exception_template)
        return FileResponse(err_file_path, headers=headers,media_type = media_type)
    # if query_df.empty:
    #     raise HTTPException(status_code=404, detail="Data not found")
    return FileResponse(file_path, headers=headers,media_type = media_type)
