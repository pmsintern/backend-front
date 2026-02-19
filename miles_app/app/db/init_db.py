from sqlalchemy.orm import Session
from app.api.deps import pms_session
from sqlalchemy import text

from app.models.deal_allocation import Category, Strategy, Custodian, Broker
from app.scripts.update_clientaccount import clientaccount_data


def init_db(db: Session) -> None:
    try:
        # Write database initial queries.

        print("before upserting initial data")

        ##### Create a initial category #####
        category_query = text("SELECT [status_code],[status_desc] FROM [PMSIntegra_Live].[dbo].[HDR_Client_Status] \
                            order by status_code asc;")
        category_exists = db.query(Category.id).count()
        category_data = tuple(pms_session.execute(category_query))

        # print(category_data)

        if category_exists != len(category_data):
            print(category_exists, "/", len(category_data), "records - Updating category data...")
            db.execute(text("TRUNCATE TABLE category RESTART IDENTITY CASCADE;"))

            category_in = [Category(category_name = category[1], category_code = category[0]) for category in category_data]
            db.bulk_save_objects(category_in)
            db.commit()

        ######################################


        ##### Create a initial Strategy #####
        strategy_query = text("SELECT [SchemeName],[StancyCode] FROM [PMSIntegra_Live].[dbo].[HDR_Scheme] order by SchemeName;")
        strategy_exists = db.query(Strategy.id).count()
        strategy_data = tuple(pms_session.execute(strategy_query))

        # print(strategy_data)

        if strategy_exists != len(strategy_data):
            print(strategy_exists, "/", len(strategy_data), "records - Updating strategy data...")
            db.execute(text("TRUNCATE TABLE strategy RESTART IDENTITY CASCADE;"))

            strategy_in = [Strategy(strategy_name = strategy[0], strategy_shortname = strategy[1], \
                                strategy_clubcode = strategy[1]) for strategy in strategy_data]
            db.bulk_save_objects(strategy_in)
            db.commit()

        ######################################


        ##### Create a initial Custodian #####
        custodian_less = db.query(Custodian.id).limit(2).count() < 2

        if custodian_less:
            print("Updating custodian data...")
            db.execute(text("TRUNCATE TABLE custodian RESTART IDENTITY CASCADE;"))

            custodian_in = [
                            Custodian(custody_name= "HDFC BANK LIMITED",deal_file= True,trade_file= False),
                            Custodian(custody_name= "KOTAK MAHINDRA BANK LIMITED",deal_file= True,trade_file= True)
                            ]
            db.bulk_save_objects(custodian_in)
            db.commit()

        ######################################


        ##### Create a initial Client account #####
        print("Updating clientaccount data...")
        clientaccount_data(db= db)

        ######################################


        ##### Create a initial Broker #####
        broker_less = db.query(Broker.id).limit(12).count() < 12

        if broker_less:
            print("Updating broker data...")
            db.execute(text("TRUNCATE TABLE broker RESTART IDENTITY;"))

            broker_in = [
                            Broker(broker_name="Ambit Capital Private Limited", sebi_no="INZ000259334", strategy_id=1, 
                                buy_ucc="01D610", sell_ucc="01D610S", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEBAMBI", hdfc_bse="BSEBAMBI"),

                            Broker(broker_name="Ambit Capital Private Limited", sebi_no="INZ000259334", strategy_id=5, 
                                buy_ucc="01D611", sell_ucc="01D611S", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEBAMBI", hdfc_bse="BSEBAMBI"),

                            Broker(broker_name="Ambit Capital Private Limited", sebi_no="INZ000259334", strategy_id=3, 
                                buy_ucc="01D602", sell_ucc="01D602S", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEBAMBI", hdfc_bse="BSEBAMBI"),

                            Broker(broker_name="HDFC BANK LTD,CUSTODY OPERATIONS", sebi_no="INZ000181135", strategy_id=1, 
                                buy_ucc="DCFPLPMS1", sell_ucc="DCFPLPMS2", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEKIRCH", hdfc_bse="BSEKISAN"),

                            Broker(broker_name="HDFC BANK LTD,CUSTODY OPERATIONS", sebi_no="INZ000181135", strategy_id=3, 
                                buy_ucc="DCFPLPMS3", sell_ucc="DCFPLPMS4", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEKIRCH", hdfc_bse="BSEKISAN"),

                            Broker(broker_name="KOTAK SECURITIES LIMITED", sebi_no="INZ000200137", strategy_id=1, 
                                buy_ucc="D0HHA", sell_ucc="D0HHI", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEUDAYS", hdfc_bse="BSEUDAYS"),

                            Broker(broker_name="KOTAK SECURITIES LIMITED", sebi_no="INZ000200137", strategy_id=5, 
                                buy_ucc="D0HHB", sell_ucc="D0HHD", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEUDAYS", hdfc_bse="BSEUDAYS"),

                            Broker(broker_name="KOTAK SECURITIES LIMITED", sebi_no="INZ000200137", strategy_id=3, 
                                buy_ucc="D0HHE", sell_ucc="D0HHG", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEUDAYS", hdfc_bse="BSEUDAYS"),

                            Broker(broker_name="KOTAK SECURITIES LIMITED", sebi_no="INZ000200137", strategy_id=4, 
                                buy_ucc="D0HP2", sell_ucc="D0HOS", buy_brok_per=0.0782, sell_brok_per=0.0639, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEUDAYS", hdfc_bse="BSEUDAYS"),

                            Broker(broker_name="KOTAK SECURITIES LIMITED", sebi_no="INZ000200137", strategy_id=5, 
                                buy_ucc="D0HOY", sell_ucc="D0HOV", buy_brok_per=0.0782, sell_brok_per=0.0639, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEUDAYS", hdfc_bse="BSEUDAYS"),

                            Broker(broker_name="Prabhudas Lilladher Pvt. Ltd.", sebi_no="INZ000196637", strategy_id=3, 
                                buy_ucc="AI001", sell_ucc="AI002", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEPRALI", hdfc_bse="BSEPRALI"),

                            Broker(broker_name="Prabhudas Lilladher Pvt. Ltd.", sebi_no="INZ000196637", strategy_id=6, 
                                buy_ucc="FA001", sell_ucc="FA002", buy_brok_per=0.0780, sell_brok_per=0.0630, stt=0.1, 
                                kotak_broker="KOSEINB1", hdfc_nse="NSEPRALI", hdfc_bse="BSEPRALI")
                            ]
            db.bulk_save_objects(broker_in)
            db.commit()

        ######################################
        
        print("after upserting initial data")
    finally:
        pms_session.commit()
        pms_session.close()
