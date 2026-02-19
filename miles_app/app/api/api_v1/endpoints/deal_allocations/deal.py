import itertools
from typing import Any
import polars as pl
import pandas as pd
import io, sys, zipfile
from datetime import datetime, date

from fastapi import APIRouter, Depends, HTTPException, UploadFile, Query, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text

from app import crud, models
from app.api import deps
from app.db.session import pms_engine
from app.utils.util import insert_into_db, create_excel, create_csv, check_mandatory_col, check_null_in_mandat_col


router = APIRouter()


@router.get("/")
async def get_deal_report(
    *,
    db: Session = Depends(deps.get_db),
    query_date: date = Query(deps.get_current_date())
) -> Any:
    """
    Get Deal report.
    """
    date_str = query_date.strftime("%d%m%Y")

    cutodian_files = []

    hdfc_query = text(f"""
                        SELECT DISTINCT dealfile.id, cpbo_code as "CLIENT CODE",
                        TO_CHAR(deal_date, 'DD-MM-YYYY') || '_' || dealfile.id as "DIP/DIS NUMBER",
                        TO_CHAR(deal_date, 'DD-MM-YYYY') as "DATE", buy_sell as "SALEPUR", 
                        'C' as "C D", 'RO' as "RO", broker.hdfc_nse, broker.hdfc_bse,
                        exchange as "EXCHANGE", isin as "SECURITYISIN", symbol as "SECURITY NAME",
                        round(quantity ,4) as "QTY", round(market_rate ,4) as "GROSS RATE", 'R' as "R",
                        round(buy_sell_brokerage/quantity, 4) as "BROKERAGE RATE",
                        round(net_rate ,4) as "NET RATE", round(stt_val ,0) as "STT", round(deal_settlement_val,2) as "NET SETT VALUE",
                        'EQ' as "EQ", 0.0000 as "Stamp Duty @ 0.015"
                        FROM dealfile
                        inner join broker on dealfile.brok_seb = broker.sebi_no
                        where dealfile.custodian_id = 1 and deal_date = '{query_date}' ORDER BY dealfile.id ASC;
                    """)
    
    hdfc_df = pl.read_database(hdfc_query, db)

    if not hdfc_df.is_empty():
        hdfc_df = hdfc_df.with_columns([
            pl.when(pl.col("SALEPUR") == "B")
            .then(pl.lit("PUR"))
            .otherwise(pl.lit("SALE")).alias("SALEPUR"),
            pl.when(pl.col("EXCHANGE").is_in(["NSE", "N"]))
            .then(pl.col("hdfc_nse"))
            .otherwise(pl.col("hdfc_bse")).alias("hdfc_nse"),
            pl.lit(None).alias("col1"), pl.lit(None).alias("col2"),pl.lit(None).alias("col3"),
            pl.lit(None).alias("col4"),pl.lit(None).alias("col5"),pl.lit(None).alias("col6")
        ]).select(["CLIENT CODE", "DIP/DIS NUMBER", "DATE", "SALEPUR", "C D", "RO", "hdfc_nse", "col1",
                "EXCHANGE", "SECURITYISIN", "SECURITY NAME", "QTY", "GROSS RATE", "R", "BROKERAGE RATE",
                "NET RATE", "STT", "NET SETT VALUE", "EQ", "col2", "col3", "col4", "col5",
                "col6", "Stamp Duty @ 0.015"
        ]).rename({
            "hdfc_nse": "BROKER NAME",
        })

        # print(hdfc_df.head())
        cutodian_files.append(create_excel(hdfc_df, f"HDFC DEAL {date_str}.xls"))
    
    strategy_ndpms = crud.strategy.get_by_kwargs(db, {'strategy_shortname':"NDPMS"}).id
    strategy_dsm = crud.strategy.get_by_kwargs(db, {'strategy_shortname':"DSM"}).id

    ndpms_broker_data = db.query(models.Broker.buy_ucc, models.Broker.sell_ucc).filter_by(strategy_id = strategy_ndpms).all()
    dsm_broker_data = db.query(models.Broker.buy_ucc, models.Broker.sell_ucc).filter_by(strategy_id = strategy_dsm).all()

    ndpms_broker_list = list(itertools.chain.from_iterable(ndpms_broker_data))
    dsm_broker_list = list(itertools.chain.from_iterable(dsm_broker_data))

    kotak_trade_query = text(f"""
                                SELECT DISTINCT dealfile.id, TO_CHAR(deal_date, 'DD-MM-YYYY') as "TRADE DATE", trade_bo_code,
                                broker.kotak_broker as "BROKER CODE / BIC", isin as "INSTRUMENT ISIN",
                                buy_sell as "BUY/SELL FLAG", quantity as "QTY", market_rate as "COST",
                                buy_sell_brokerage as "BROKERAGE", round(deal_settlement_val,2) as "NET AMOUNT", null as "COL 10",
                                null as "COL 11", 'C' as "CLH FLAG", TO_CHAR(deal_date, 'DD-MM-YYYY') || '_' || dealfile.id as "DEAL REF NO",
                                null as "COL 14", TO_CHAR(deal_date + INTERVAL '1 day', 'DD-MM-YYYY') AS "SETTLEMENT DATE",
                                round(stt_val ,0) as "STT", exchange as "EXCHANGE CODE", 'NSDL' as "DEPOSITORY CODE", 1 as "DEAL TYPE",
                                0 as "STAMP DUTY", total_deal_settlement_val
                                FROM dealfile 
                                inner join broker on dealfile.brok_seb = broker.sebi_no
                                where dealfile.custodian_id = 2  and deal_date = '{query_date}' 
                                and (dealfile.trade_bo_code = broker.buy_ucc or dealfile.trade_bo_code = broker.sell_ucc)
                                ORDER BY dealfile.id ASC
                            """)

    kotak_trade_df = pl.read_database(kotak_trade_query, db)

    if not kotak_trade_df.is_empty():
        kotak_trade_df = kotak_trade_df.with_columns([
            pl.when(pl.col("BUY/SELL FLAG") == "B")
            .then(pl.lit("RVP"))
            .otherwise(pl.lit("DVP")).alias("BUY/SELL FLAG"),

            pl.when(pl.col("trade_bo_code").is_in(ndpms_broker_list))
            .then(pl.lit("8001177443"))
            .otherwise(
                pl.when(pl.col("trade_bo_code").is_in(dsm_broker_list))
                .then(pl.lit("8001177444"))
                .otherwise(pl.col("trade_bo_code"))  # Default value if no conditions are met
            )
            .alias("CUSTODY ACCOUNT NO"),
            
            pl.when(pl.col("trade_bo_code").is_in(ndpms_broker_list))
            .then(pl.lit("IN303173"))
            .otherwise(
                pl.when(pl.col("trade_bo_code").is_in(dsm_broker_list))
                .then(pl.lit("IN303173"))
                .otherwise(pl.col("trade_bo_code"))  # Default value if no conditions are met
            )
            .alias("DP ID"),
            
            pl.when(pl.col("trade_bo_code").is_in(ndpms_broker_list))
            .then(pl.lit("20434737"))
            .otherwise(
                pl.when(pl.col("trade_bo_code").is_in(dsm_broker_list))
                .then(pl.lit("20434753"))
                .otherwise(pl.col("trade_bo_code"))  # Default value if no conditions are met
            )
            .alias("CLIENT ID")
        ]).group_by(["total_deal_settlement_val"]).agg([
            pl.col("TRADE DATE").first().alias("TRADE DATE"),
            pl.col("CUSTODY ACCOUNT NO").first().alias("CUSTODY ACCOUNT NO"),
            pl.col("BROKER CODE / BIC").first().alias("BROKER CODE / BIC"),
            pl.col("INSTRUMENT ISIN").first().alias("INSTRUMENT ISIN"),
            pl.col("BUY/SELL FLAG").first().alias("BUY/SELL FLAG"),
            pl.col("QTY").sum().alias("QTY"),
            pl.col("COST").first().alias("COST"),
            pl.col("BROKERAGE").sum().alias("BROKERAGE"),
            pl.col("NET AMOUNT").sum().alias("NET AMOUNT"),
            pl.col("COL 10").first().alias("COL 10"),
            pl.col("COL 11").first().alias("COL 11"),
            pl.col("CLH FLAG").first().alias("CLH FLAG"),
            pl.col("DEAL REF NO").first().alias("DEAL REF NO"),
            pl.col("COL 14").first().alias("COL 14"),
            pl.col("SETTLEMENT DATE").first().alias("SETTLEMENT DATE"),
            pl.col("DP ID").first().alias("DP ID"),
            pl.col("CLIENT ID").first().alias("CLIENT ID"),
            pl.col("STT").sum().alias("STT"),
            pl.col("EXCHANGE CODE").first().alias("EXCHANGE CODE"),
            pl.col("DEPOSITORY CODE").first().alias("DEPOSITORY CODE"),   
            pl.col("DEAL TYPE").first().alias("DEAL TYPE"),
            pl.col("STAMP DUTY").first().alias("STAMP DUTY")
        ]).drop(['total_deal_settlement_val'])

        cutodian_files.append(create_csv(kotak_trade_df, f"KOTAK {date_str}_Trade File.csv"))
    
    kotak_buy_query = text(f"""
                            SELECT trade_bo_code as "DF CLIENT CODE", cpbo_code as "RF CLIENT CODE", 
                            isin as "INSTRUMENT CODE / ISIN", TO_CHAR(deal_date, 'DD-MM-YYYY') as "DEAL DATE",
                            quantity as "QUANTITY", round(deal_settlement_val,2) as "PRICE.", exchange as "Traded Exchange Code",
                            'N' as "Type of Deal", 'BUY' as "BUY/SELL"
                            FROM dealfile
                            where dealfile.custodian_id = 2 and buy_sell = 'B'  and deal_date = '{query_date}'
                            ORDER BY dealfile.id ASC
                            """)
    
    kotak_buy_df = pl.read_database(kotak_buy_query, db)

    if not kotak_buy_df.is_empty():
        kotak_buy_df = kotak_buy_df.with_columns([
            pl.when(pl.col("DF CLIENT CODE").is_in(ndpms_broker_list))
            .then(pl.lit("8001177443"))
            .otherwise(
                pl.when(pl.col("DF CLIENT CODE").is_in(dsm_broker_list))
                .then(pl.lit("8001177444"))
                .otherwise(pl.lit(""))  # Default value if no conditions are met
            )
            .alias("DF CLIENT CODE"),
        ])

        cutodian_files.append(create_csv(kotak_buy_df, f"KOTAK DEAL {date_str} DCFPL -Buy Allocation.csv"))

    kotak_sell_query = text(f"""
                             SELECT cpbo_code as "DF CLIENT CODE", trade_bo_code as "RF CLIENT CODE",
                             isin as "INSTRUMENT CODE / ISIN", TO_CHAR(deal_date, 'DD-MM-YYYY') as "DEAL DATE",
                             quantity as "QUANTITY", round(deal_settlement_val,2) as "PRICE.", exchange as "Traded Exchange Code",
                             'N' as "Type of Deal", 'SELL' as "BUY/SELL"
                             FROM dealfile
                             where dealfile.custodian_id = 2 and buy_sell = 'S'  and deal_date = '{query_date}' 
                             ORDER BY dealfile.id ASC
                             """)
        
    kotak_sell_df = pl.read_database(kotak_sell_query, db)

    if not kotak_sell_df.is_empty():
        kotak_sell_df = kotak_sell_df.with_columns([
            pl.when(pl.col("RF CLIENT CODE").is_in(ndpms_broker_list))
            .then(pl.lit("8001177443"))
            .otherwise(
                pl.when(pl.col("RF CLIENT CODE").is_in(dsm_broker_list))
                .then(pl.lit("8001177444"))
                .otherwise(pl.lit(""))  # Default value if no conditions are met
            ).alias("RF CLIENT CODE"),
        ])

        cutodian_files.append(create_csv(kotak_sell_df, f"KOTAK DEAL {date_str} DCFPL -SELL Allocation.csv"))


    trade_done_query = text(f"""
                            SELECT brok_seb as "cbrokseb", cont_no as "ccontno", exchange as "cexchange",
                            TO_CHAR(deal_date, 'DD-MM-YYYY') as "dtradedate", segment as "csegment", RIGHT(settlement_no::text, 3) as "nsettleno",
                            trade_year as "cyear", bo_code as "cbocode", bse_code as "cbsecode", symbol as "cnsesymbol",
                            series as "series", isin as "cscripisin", scrip_name as "cscripname", buy_sell as "cbs",
                            quantity as "ntradeqty", market_rate as "nmarkrate", net_rate as "nnetrate", 0 as "nservtax",
                            round(stt_val ,0) as "ntrantax", 0 as "nothtax", TO_CHAR(deal_date, 'DD-MM-YYYY') as "dpayindt",
                            TO_CHAR(deal_date, 'DD-MM-YYYY') as "dpayoutdt",
                            TO_CHAR(deal_date, 'DD-MM-YYYY') as "dcashin", TO_CHAR(deal_date, 'DD-MM-YYYY') as "dcashout"
                            FROM public.dealfile where deal_date = '{query_date}';
                         """)
    
    trade_done_df = pl.read_database(trade_done_query, db)

    if not trade_done_df.is_empty():
        cutodian_files.append(create_excel(trade_done_df, f"TRADE DONE {date_str}.xlsx"))

    equity_trade_query = text(f"""
                            SELECT 'KOTAKSEC' as "Broker Code", bo_code as "Client code", isin as "Security Code",
                            exchange as "Exchange", buy_sell as "Transaction Type",
                            TO_CHAR(deal_date, 'DD-MM-YYYY') as "Transaction Date",
                            TO_CHAR(deal_date + INTERVAL '1 day', 'DD-MM-YYYY') as "Settlement Date",
                            round(quantity ,4) as "Quantity", round(market_rate ,4) as "Price",
                            round(buy_sell_brokerage/quantity, 4) as "Brokerage Per Share",
                            0 as "Service Tax Per Share", 'F' as "Settlement Flag", 0 as "Market Rate",
                            'CASH' as "Cash Symbol code", round(stt_val ,0) as "Security Transaction Tax", null as "Accrued Interest",
                            null as "Block Id", null as "Transaction Reference", null as "Description",
                            null as "Cheque number", null as "Cheque details", null as "bankref", null as "ADVEXCFLAG / subfolio",
                            null as "tottranfee", null as "tottranfee_stax", TO_CHAR(deal_date + INTERVAL '1 day', 'DD-MM-YYYY') as "cashsetdate",
                            trade_bo_code, cpbo_code, total_deal_settlement_val
                            FROM public.dealfile
                            where dealfile.custodian_id = 2  and deal_date = '{query_date}' ORDER BY dealfile.id ASC;
                            """)
    
    equity_trade_df = pl.read_database(equity_trade_query, db)

    if not equity_trade_df.is_empty():
        equity_trade_df = equity_trade_df.with_columns([
            pl.when(pl.col("Transaction Type") == "B")
            .then(pl.col("trade_bo_code"))
            .otherwise(pl.col("cpbo_code")).alias("DF Custody Code"),
            pl.when(pl.col("Transaction Type") == "B")
            .then(pl.col("cpbo_code"))
            .otherwise(pl.col("trade_bo_code")).alias("RF Custody Code")
        ])

        equity_trade_df = equity_trade_df.with_columns([
            pl.when(pl.col("Transaction Type") == "B")
            .then(pl.lit("BY-"))
            .otherwise(pl.lit("SL+")).alias("Transaction Type"),

            pl.when(pl.col("DF Custody Code").is_in(ndpms_broker_list))
            .then(pl.lit("8001177443"))
            .otherwise(
                pl.when(pl.col("DF Custody Code").is_in(dsm_broker_list))
                .then(pl.lit("8001177444"))
                .otherwise(pl.col("DF Custody Code"))
            ).alias("DF Custody Code"),

            pl.when(pl.col("RF Custody Code").is_in(ndpms_broker_list))
            .then(pl.lit("8001177443"))
            .otherwise(
                pl.when(pl.col("RF Custody Code").is_in(dsm_broker_list))
                .then(pl.lit("8001177444"))
                .otherwise(pl.col("RF Custody Code"))
            ).alias("RF Custody Code")
        ]).drop(['trade_bo_code', 'cpbo_code', 'total_deal_settlement_val'])

        cutodian_files.append(create_excel(equity_trade_df, f"Kotak FA EquityTrade {date_str}.xls"))
    
    # Create a zip file in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for filename, buffer in cutodian_files:
            zip_file.writestr(filename, buffer.getvalue())
    
    # Seek to the beginning of the buffer to ensure it is read from the start
    zip_buffer.seek(0)

    return StreamingResponse(zip_buffer, media_type="application/zip",
                             headers={"Content-Disposition": f'attachment; filename="Custodian File {date_str}.zip"'})


@router.post("/")    # response_model=schemas.DealFile
async def create_deal_report(
    *,
    db: Session = Depends(deps.get_db),
    upload_deal: UploadFile,
    upload_trade: UploadFile,
    background_tasks: BackgroundTasks
) -> Any:
    """
    Create Deal report.
    """
    # try:
    file_date = date.today()
    # Read the uploaded file as bytes
    dealfile_bytes = await upload_deal.read()
    tradefile_bytes = await upload_trade.read()

    # Convert bytes to a buffer for Polars
    dealfile_buffer = io.BytesIO(dealfile_bytes)
    tradefile_buffer = io.BytesIO(tradefile_bytes)

    # Read the Excel file
    deal_df = pl.read_excel(dealfile_buffer)
    upload_trade_df = pl.read_excel(tradefile_buffer)
    
    deal_mandate_col = ("CLIENTCODE","Date","SALE/PUR","ISIN","SYMBOL","QTY")
    missing_deal_columns = check_mandatory_col(df= deal_df, mandatory_columns= deal_mandate_col)
    if missing_deal_columns:
        raise HTTPException(status_code=400, detail= f"Missing mandatory columns in deal file: {', '.join(missing_deal_columns)}", \
                            headers={'Content-Type': 'application/json'})
    
    deals_null_columns = check_null_in_mandat_col(df= deal_df, mandatory_columns= deal_mandate_col)
    if deals_null_columns:
        raise HTTPException(status_code=400, detail= f"Mandatory columns contain null values in deal file: {', '.join(deals_null_columns)}", \
                        headers={'Content-Type': 'application/json'})

    trade_mandate_col = ("cbrokseb","cexchange","cbocode","cscripisin","cbs","ntradeqty","nmarkrate","stlmtValue","ccontno",
                            "csegment","nsettleno","cyear","series","dtradedate","cbsecode","cnsesymbol","cscripname","nnetrate",
                            "nservtax","ntrantax","nothtax","dpayindt","dpayoutdt","dcashin","dcashout")
    missing_trade_columns = check_mandatory_col(df= upload_trade_df, mandatory_columns= trade_mandate_col)
    if missing_trade_columns:
        raise HTTPException(status_code=400, detail= f"Missing mandatory columns in trade file: {', '.join(missing_trade_columns)}", \
                            headers={'Content-Type': 'application/json'})
    
    trades_null_columns = check_null_in_mandat_col(df= upload_trade_df, mandatory_columns= trade_mandate_col[:13])
    if trades_null_columns:
        raise HTTPException(status_code=400, detail= f"Mandatory columns contain null values in trade file: {', '.join(trades_null_columns)}", \
                            headers={'Content-Type': 'application/json'})
    
    sale_pur_valid_values = ["PUR", "BUY", "SELL", "SALE"]
    invalid_values = deal_df.filter(
        ~pl.col("SALE/PUR").str.strip_chars().str.to_uppercase().is_in(sale_pur_valid_values)
    )
    if len(invalid_values) > 0:
        raise HTTPException(status_code=400, detail=f"Invalid values found in 'SALE/PUR' column: {invalid_values['SALE/PUR'].to_list()}", \
                            headers={'Content-Type': 'application/json'})

    deal_df = deal_df.with_columns([
        pl.col("CLIENTCODE").str.strip_chars().alias("CLIENTCODE"),
        pl.col("SALE/PUR").str.strip_chars().str.to_uppercase().alias("SALE/PUR"),
        pl.col("ISIN").str.strip_chars().alias("ISIN"),
        pl.col("QTY").cast(pl.Float64).alias("QTY")
    ]).rename({
        "CLIENTCODE": "BOCODE"
    })

    upload_trade_df = upload_trade_df.with_columns([
        pl.col("cbrokseb").str.strip_chars().alias("cbrokseb"),
        pl.col("cexchange").str.strip_chars().alias("cexchange"),
        pl.col("csegment").str.strip_chars().alias("csegment"),
        pl.col("cbocode").str.strip_chars().alias("cbocode"),
        pl.col("cnsesymbol").str.strip_chars().alias("cnsesymbol"),
        pl.col("series").str.strip_chars().alias("series"),
        pl.col("cscripisin").str.strip_chars().alias("cscripisin"),
        pl.col("cbs").str.strip_chars().alias("cbs")
    ])

    # Add an explicit index column
    deal_df = deal_df.with_columns(pl.arange(1, deal_df.height+1).alias("row_index"))

    client_codes = db.query(models.ClientAccount.bo_code, models.ClientAccount.client_name, models.ClientAccount.pool, 
                            models.ClientAccount.strategy_id, models.Strategy.strategy_shortname, 
                            models.ClientAccount.custodian_id, models.ClientAccount.cpbo_code,
                            models.ClientAccount.country, models.ClientAccount.nri_type).join(
                                models.Strategy, models.ClientAccount.strategy_id == models.Strategy.id, isouter=True
                            ).all()
    client_codes = (tuple(row) for row in client_codes)
    client_codes = pl.DataFrame(client_codes, ['BOCODE','Clientname','Pool','strategy','Scheme','custodian','cpbo_code',
                                            'country','nri_type'], orient="row")
    deal_df = deal_df.join(client_codes, on="BOCODE", how="left")

    pool_client = deal_df.filter(pl.col("Pool") == 'true').select(
        ['strategy', 'ISIN', 'SALE/PUR', 'QTY', 'Pool', 'BOCODE']   #,'SYMBOL'
    )
    non_pool_client = deal_df.filter(pl.col("Pool") == 'false').rename({
        "QTY": "qty"
    }).select(['strategy', 'ISIN', 'SALE/PUR', 'qty', 'Pool', 'BOCODE'])    #,'SYMBOL'

    print("Pool",pool_client)
    print("Non Pool",non_pool_client)

    trade_df = upload_trade_df.select([
        "cbrokseb","ccontno","cexchange","csegment","nsettleno",
        "cyear","cbocode","cbsecode", "series",
        pl.col("cscripisin").alias("ISIN"),
        "cscripname", pl.col("cbs").alias("SALE/PUR"),
        pl.col("ntradeqty").cast(pl.Float64).alias("qty"),
        pl.col("ntradeqty").cast(pl.Float64).alias("ntradeqty"),
        pl.col("nmarkrate").cast(pl.Float64).alias("nmarkrate"),
        pl.col("nnetrate").cast(pl.Float64).alias("nnetrate"),
        pl.col("stlmtValue").cast(pl.Float64).alias("stlmtValue"),
        pl.col("cbocode").alias("BOCODE")
    ]).with_columns([
        pl.when(pl.col("cexchange").is_in(["N","NSE"]))
        .then(pl.lit("NSE"))
        .otherwise(pl.lit("BSE")).alias("cexchange")
    ])

    # print("trade",trade_df)

    deal_pool_qty_df = pool_client.group_by(['strategy', 'ISIN', 'SALE/PUR']).agg([
        pl.col("QTY").sum().alias("qty"),  # Sum only the conditional_qty based on pool
        pl.col("Pool").first().alias("Pool"),
        pl.col("BOCODE").first().alias("BOCODE"),
        # pl.col("SYMBOL").first().alias("SYMBOL")
    ])

    print("deal_pool_qty_df",deal_pool_qty_df)

    deal_qty_df =  pl.concat([deal_pool_qty_df, non_pool_client])

    print("deal_qty_df",deal_qty_df)
    
    deal_df = deal_df.join(deal_qty_df, on=["ISIN", "SALE/PUR", "strategy"], how="left", coalesce=True)
    deal_df = deal_df.with_columns(
        pl.when(pl.col("SALE/PUR").is_in(["PUR","BUY"])).then(pl.lit("B")).otherwise(pl.lit("S")).alias("SALE/PUR")
        ).drop(['Pool_right','BOCODE_right'])
    
    print("deal_df",deal_df.columns)

    deal_pool_df = deal_df.filter(pl.col("Pool") == True)
    deal_non_pool_df = deal_df.filter(pl.col("Pool") == False, pl.col("QTY") == pl.col("qty"))
    
    print("deal_non_pool_df", deal_non_pool_df)

    deal_df = pl.concat([deal_pool_df, deal_non_pool_df])

    df_pool_combined = deal_pool_df.join(trade_df, on=["ISIN", "SALE/PUR", "qty"], how="left", coalesce=True).drop(
        ['BOCODE_right']
    )

    df_nonpool_combined = deal_non_pool_df.join(trade_df, on=["BOCODE","ISIN", "SALE/PUR", "qty"], how="left", coalesce=True)
    
    print(df_pool_combined.columns)
    print(df_nonpool_combined.columns)

    df_combined = pl.concat([df_pool_combined, df_nonpool_combined])
    print('df_combined', df_combined)

    faulty_deal_pl = df_combined.filter(pl.col("nmarkrate").is_null())

    if not faulty_deal_pl.is_empty():
        non_pool_client_query = text(f"""
                                    Select BackOfficeCodeEquity, nseparticipantcode, custbrokacno, A.client_code, pan_no, 
                                    ClientName, D.SchemeName AS SchemeCodename , STATUS_CODE, Active, Activedate
                                    from HDR_Client A
                                    Left join HDR_Scheme D on A.SchemeCode=D.SchemeCode  
                                    where active = 'A' AND SubBrokerCode IS NOT NULL and ACTIVE = 'a' AND STATUS_CODE <> 17 
                                    AND poolaccount = 0 ORDER BY SCHEMECODENAME, ACTIVEDATE ASC 
                                    """)
        
        non_pool_client_df = pl.read_database(non_pool_client_query, pms_engine)

        # Find out faulty entries from both nd trade file.
        faulty_trade_pl = trade_df.join(deal_df, on=["ISIN", "SALE/PUR", "qty"], how="anti", coalesce=True).drop(['qty','BOCODE']).rename(
            {'ISIN': "cscripisin", 'SALE/PUR': "cbs"}
        )
        faulty_deal_pl = pl.from_pandas(faulty_deal_pl.to_pandas().dropna(axis=1, how='all'))
        faulty_file_pl = pl.concat([faulty_deal_pl,faulty_trade_pl], how='horizontal')
        faulty_file_pl = faulty_file_pl.select(
            ['BOCODE','Date','SALE/PUR','cbs','ISIN','cscripisin','SYMBOL','QTY','ntradeqty','Clientname',
            'Pool','cbrokseb','cbocode']
        )
        # print(faulty_file_pl)
        faulty_cbs = faulty_file_pl.filter(pl.col('SALE/PUR') != pl.col('cbs'))
        faulty_isin = faulty_file_pl.filter(pl.col('ISIN') != pl.col('cscripisin'))
        faulty_qty = faulty_file_pl.filter(pl.col('QTY') != pl.col('ntradeqty'))
        
        if not faulty_cbs.is_empty():
            faulty_cbs = faulty_cbs.with_columns(pl.lit("SALE/PUR is not matching").alias("Reason")).to_pandas()
            print(faulty_cbs)
        else:
            faulty_cbs = faulty_cbs.to_pandas()
        if not faulty_isin.is_empty():
            faulty_isin = faulty_isin.with_columns(pl.lit("ISIN is not matching").alias("Reason")).to_pandas()
            print(faulty_isin)
        else:
            faulty_isin = faulty_isin.to_pandas()
        if not faulty_qty.is_empty():
            faulty_qty = faulty_qty.with_columns(pl.lit("Quantity is not matching").alias("Reason")).to_pandas()
            print(faulty_qty)
        else:
            faulty_qty = faulty_qty.to_pandas()
    
        
        faulty_file_pd = pd.concat([faulty_cbs,faulty_isin,faulty_qty])

        # Convert to pandas
        df_combined_pd = df_combined.to_pandas()
        non_pool_client_pd = non_pool_client_df.to_pandas()

        # Create in-memory Excel file
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df_combined_pd.to_excel(writer, sheet_name='sheet1', index=False)
            non_pool_client_pd.to_excel(writer, sheet_name='Non-Pool Client', index=False)
            faulty_file_pd.to_excel(writer, sheet_name='Faulty entries', index=False)
        output.seek(0)

        headers = {'Content-Disposition': f'attachment; filename="Faulty File {str(file_date)}.xlsx"'}
        media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        return StreamingResponse(output, media_type=media_type, headers=headers)

    print(df_combined,df_combined["row_index"])

    # Find rows where "qty" != "trade_qty"
    mismatched_rows = df_combined.filter(pl.col("ntradeqty") != pl.col("qty")).select("row_index")

    # Return row indices where values do not match
    if not mismatched_rows.is_empty():
        return {"mismatched_row_indices": mismatched_rows["row_index"].to_list()}

    df_combined = df_combined.unique().with_columns([
        (pl.col("nmarkrate") * pl.col("QTY")).round(4).alias("totalvalue"),
        (pl.col("nmarkrate") * pl.col("qty")).round(4).alias("totalvalue_sum")
        ])
    # print("df_combined",df_combined)

    broker_data = db.query(models.Broker.sebi_no, models.Broker.strategy_id,models.Broker.buy_ucc, models.Broker.sell_ucc, models.Broker.buy_brok_per,\
                        models.Broker.sell_brok_per, models.Broker.stt, models.Broker.applicable_on_nri).all()
    broker_data = (tuple(row) for row in broker_data)
    
    broker_df = pl.DataFrame(broker_data, ['cbrokseb', 'strategy', 'buy_ucc', 'sell_ucc', 'buy_brok_per', 
                                            'sell_brok_per', 'stt', 'apply_on_nri'], orient="row"
                                        )
    
    # exception for NRI client brokerage
    print(broker_df["apply_on_nri"], type(broker_df["apply_on_nri"]))
    apply_on_nri = broker_df.filter(pl.col("apply_on_nri") == True).select(pl.col("cbrokseb"))

    broker_df = broker_df.drop("apply_on_nri")

    df_br_combined = df_combined.join(broker_df, on=["cbrokseb", "strategy"], how="left")

    df_br_pool = df_br_combined.filter((pl.col("Pool") == True)).filter(
        (pl.col("cbocode") == pl.col("buy_ucc")) | (pl.col("cbocode") == pl.col("sell_ucc"))
    )

    df_br_non_pool = df_br_combined.filter(pl.col("Pool") == False)

    df_br_combined = pl.concat([df_br_pool, df_br_non_pool])

    print("br_pool",df_br_pool['row_index'],df_br_pool)
    print("br_non_pool",df_br_non_pool['row_index'],df_br_non_pool)

    unique_brokerage_data = db.query(
        models.ScripIsinBrokerUniqueBrokerage.id, models.ScripIsin.scrip_isin, models.ScripIsin.symbol, models.BrokerUniqueBrokerage.sebi_no, \
        models.BrokerUniqueBrokerage.buy_brok_per, models.BrokerUniqueBrokerage.sell_brok_per
    ).join(
        models.ScripIsin, models.ScripIsinBrokerUniqueBrokerage.scripisin_id == models.ScripIsin.id
    ).join(
        models.BrokerUniqueBrokerage, models.ScripIsinBrokerUniqueBrokerage.brokeruniquebrokerage_id == models.BrokerUniqueBrokerage.id
    ).filter(models.ScripIsinBrokerUniqueBrokerage.active == True)

    unique_brokerage_data = (tuple(row) for row in unique_brokerage_data)
    unique_brokerage_df = pl.DataFrame(unique_brokerage_data, \
                                        ['id', 'scrip_isin', 'SYMBOL', 'broker_sebino', 'unique_buy_brok', 'unique_sell_brok'], \
                                        orient='row'
                                    ).drop(["id"])
    
    unique_brokerage_df = unique_brokerage_df.with_columns([
        pl.col("broker_sebino").alias("cbrokseb"),
    ])

    unique_symbol_list = unique_brokerage_df['SYMBOL'].unique()

    df_br_combined = df_br_combined.join(unique_brokerage_df, on=["cbrokseb", "SYMBOL"], how="left")

    """
    condition:-
        1. If symbol is in "ScripIsinBrokerUniqueBrokerage.scripisin_id" table and broker is matching the broker entry in 
        "ScripIsinBrokerUniqueBrokerage.brokeruniquebrokerage.broker" then apply unique buy/sell brokerage
        (it does not matter if client is NRI or not).
        otherwise If client is NRI and applicable_on_NRI flag is false/not set then apply normal buy brokerage for both 
        buy/sell entry, else apply normal buy brokerage for buy entry and normal sell brokerage for sell entry.

        2. If symbol is in "ScripIsinBrokerUniqueBrokerage.scripisin_id" table then set stt value as 0
        otherwise calculate stt % value from stored data.
    """
    df_br_combined = df_br_combined.with_columns(
        # 1.
        pl.when(
            pl.col("SYMBOL").str.strip_chars().is_in(unique_symbol_list), 
            pl.col("cbrokseb") == pl.col("broker_sebino")
        ).then(
            pl.when(pl.col("SALE/PUR") == "B").then(pl.col("totalvalue") * (pl.col("unique_buy_brok")/100))
            .otherwise(pl.col("totalvalue") * (pl.col("unique_sell_brok")/100))
        ).otherwise(
            pl.when(
                (pl.col("country") is deals_null_columns("country column is blank") != pl.lit("INDIA")) & (~pl.col("cbrokseb").is_in(apply_on_nri))
            ).then(
                pl.col("totalvalue") * (pl.col("buy_brok_per")/100)
            ).otherwise(
                pl.when(pl.col("SALE/PUR") == "B").then(pl.col("totalvalue") * (pl.col("buy_brok_per")/100))
                .otherwise(pl.col("totalvalue") * (pl.col("sell_brok_per")/100))
            )
        ).round(4).alias("buy_sell_brok"),
        # 2.
        pl.when(pl.col("SYMBOL").str.strip_chars().is_in(unique_symbol_list)).then(pl.lit(0)).otherwise(
            pl.col("totalvalue") * (pl.col("stt")/100)).round(2).alias("stt_val"),
        # 1.
        pl.when(
            pl.col("SYMBOL").str.strip_chars().is_in(unique_symbol_list), 
            pl.col("cbrokseb") == pl.col("broker_sebino")
        ).then(
            pl.when(pl.col("SALE/PUR") == "B").then(pl.col("totalvalue_sum") * (pl.col("unique_buy_brok")/100))
            .otherwise(pl.col("totalvalue_sum") * (pl.col("unique_sell_brok")/100))
        ).otherwise(
            pl.when(
                (pl.col("country") != pl.lit("INDIA")) & (~pl.col("cbrokseb").is_in(apply_on_nri))
            ).then(
                pl.col("totalvalue_sum") * (pl.col("buy_brok_per")/100)
            ).otherwise(
                pl.when(pl.col("SALE/PUR") == "B").then(pl.col("totalvalue_sum") * (pl.col("buy_brok_per")/100))
                .otherwise(pl.col("totalvalue_sum") * (pl.col("sell_brok_per")/100))
            )
        ).round(4).alias("total_buy_sell_brok"),
        # 2.
        pl.when(pl.col("SYMBOL").str.strip_chars().is_in(unique_symbol_list)).then(pl.lit(0)).otherwise(
            pl.col("totalvalue_sum") * (pl.col("stt")/100)).round(2).alias("total_stt_val")
    ).unique(["row_index"]).drop(["buy_ucc", "sell_ucc", "buy_brok_per", "sell_brok_per", "stt",
                                    "scrip_isin", "broker_sebino", "unique_buy_brok", "unique_sell_brok"])

    # print("df_br_combined",df_br_combined)

    df_final = df_br_combined.with_columns(
        pl.when(pl.col("SALE/PUR") == "B").then((pl.col("totalvalue") + pl.col("buy_sell_brok"))/pl.col("QTY"))
        .otherwise((pl.col("totalvalue") - pl.col("buy_sell_brok"))/pl.col("QTY")).round(4).alias("net_rate"),

        # pl.when(pl.col("SALE/PUR") == "B").then(pl.col("totalvalue") + (pl.col("buy_sell_brok") + pl.col("stt_val")))
        # .otherwise(((pl.col("totalvalue") - pl.col("buy_sell_brok")).abs()) - pl.col("stt_val")).round(4).alias("settlement_val"),
        
        # pl.when(pl.col("SALE/PUR") == "B").then(pl.col("totalvalue_sum") + (pl.col("total_buy_sell_brok") + pl.col("total_stt_val")))
        # .otherwise(((pl.col("totalvalue_sum") - pl.col("total_buy_sell_brok")).abs()) - pl.col("total_stt_val")).round(4).alias("total_settlement_val")
    ).with_columns(
        pl.when(pl.col("SALE/PUR") == "B").then((pl.col("net_rate")*pl.col("QTY")+pl.col("stt_val")))
        .otherwise((pl.col("net_rate")*pl.col("QTY")-pl.col("stt_val"))).alias("settlement_val"),

        pl.when(pl.col("SALE/PUR") == "B").then((pl.col("net_rate")*pl.col("qty")+pl.col("total_stt_val")))
        .otherwise((pl.col("net_rate")*pl.col("qty")-pl.col("total_stt_val"))).alias("total_settlement_val")
    ).with_columns(
        ((pl.col("total_settlement_val") - pl.col("stlmtValue")).abs().round(2).alias('settlement_diff'))
    )

    print("df_final", df_final)

    df_final = df_final.sort(by=["row_index"]).drop(["strategy", "ntradeqty", "row_index", "qty"])

    # if deal_df.height != df_final.height:
    #     raise HTTPException(status_code=409, detail=f"Deal file row's does not match final output.")

    deal_data = df_final.drop(
        [
        "Pool", "totalvalue_sum", "total_buy_sell_brok", "total_stt_val", "nnetrate", "Scheme", "Clientname",
        "country", "nri_type"
        ]
    ).rename({"BOCODE": "bo_code",
        "Date": "deal_date",
        "SALE/PUR": "buy_sell",
        "ISIN": "isin",
        "SYMBOL": "symbol",
        "cexchange": "exchange",
        "QTY": "quantity",
        "nmarkrate": "market_rate",
        "stlmtValue": "trade_settlement_val",
        "cbrokseb": "brok_seb",
        "totalvalue": "total_val",
        "buy_sell_brok": "buy_sell_brokerage",
        "stt_val": "stt_val",
        "net_rate": "net_rate",
        "settlement_val": "deal_settlement_val",
        "total_settlement_val": "total_deal_settlement_val",
        "settlement_diff": "settlement_diff",
        "cpbo_code": "cpbo_code",
        "cbocode":"trade_bo_code",
        "custodian": "custodian_id",
        "ccontno": "cont_no",
        "csegment": "segment",
        "nsettleno": "settlement_no",
        "cyear": "trade_year",
        "cbsecode": "bse_code",
        "series": "series",
        "cscripname": "scrip_name"})    

    trade_data = upload_trade_df.rename({
        "cbrokseb": "brok_seb",
        "ccontno": "cont_no",
        "cexchange": "exchange",
        "dtradedate": "trade_date",
        "csegment": "segment",
        "nsettleno": "settlement_no",
        "cbocode": "bo_code",
        "cnsesymbol": "nse_symbol",
        "series": "series",
        "cscripisin":"scrip_isin",
        "cbs": "bs",
        "ntradeqty": "trade_qty",
        "nmarkrate": "market_rate",
        "nnetrate": "net_rate",
        "ntrantax": "transaction_tax",
        "stlmtValue": "settlement_val"
    }).with_columns([
        pl.col("trade_date").str.strptime(pl.Date,"%d/%m/%Y").dt.strftime("%Y/%m/%d").alias("trade_date")
    ]).select([
        "brok_seb", "cont_no", "exchange", "trade_date", "segment", "settlement_no", "bo_code", "nse_symbol", "series",
        "scrip_isin", "bs", "trade_qty", "market_rate", "net_rate", "transaction_tax", "settlement_val"
    ])

    deal_date = deal_data.select(pl.col("deal_date").first())[0,0]
    deal_existing_record = db.query(models.DealFile).filter(models.DealFile.deal_date == deal_date)
    deal_exist = deal_existing_record.first()

    trade_date = trade_data.select(pl.col("trade_date").first())[0,0]
    trade_existing_record = db.query(models.TradeFile).filter(models.TradeFile.trade_date == trade_date)
    trade_exist = trade_existing_record.first()


    db_deal_pd = deal_data.to_pandas()
    # Manually add default values for columns
    db_deal_pd['active'] = True  # Assuming default value for active is True
    db_deal_pd['created_at'] = datetime.now()  # Default datetime value
    db_deal_pd['updated_at'] = datetime.now()  # Default datetime value

    db_trade_pd = trade_data.to_pandas()
    # Manually add default values for columns
    db_trade_pd['active'] = True  # Assuming default value for active is True
    db_trade_pd['created_at'] = datetime.now()  # Default datetime value
    db_trade_pd['updated_at'] = datetime.now()  # Default datetime value

    # print(deal_exist, bool(deal_exist))

    if deal_exist:
        print("if deal record")
        deal_existing_record.delete(synchronize_session='fetch')
        db.commit()

    if trade_exist:
        print("if trade record")
        trade_existing_record.delete(synchronize_session='fetch')
        db.commit()

    background_tasks.add_task(insert_into_db, db_deal_pd, 'dealfile')
    background_tasks.add_task(insert_into_db, db_trade_pd, 'tradefile')

    df_final = df_final.drop(["custodian"]).with_columns([
        pl.col("nmarkrate").alias("nmarkrate"), pl.col("nmarkrate").alias("MarketRate"),
    ]).select(["BOCODE", "cpbo_code", "Clientname", "Pool", "Scheme","Date", "cexchange", "SALE/PUR",
        "ISIN", "SYMBOL", "QTY", "MarketRate", "totalvalue", "totalvalue_sum", "buy_sell_brok",
        "total_buy_sell_brok", "stt_val", "total_stt_val", "net_rate", "settlement_val", "total_settlement_val",
        "cbrokseb", "cbocode", "nmarkrate", "nnetrate", "stlmtValue", "settlement_diff"
    ]).sort(['Scheme','Pool','SYMBOL'])
    
    if df_final.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([df_final.write_csv()]), media_type="application/csv", \
                                headers={'Content-Disposition': f'attachment; filename="Deal-Trade {str(file_date)} Report.csv"'})
    # except Exception as e:
    #     exception_template = f"Traceback {type(e).__name__}: {e}, File {__file__}, Error on line {sys.exc_info()[-1].tb_lineno}\n"
    #     print(exception_template)
    #     raise HTTPException(status_code=500, detail=f"Internal Server Error {type(e).__name__}: {e}")