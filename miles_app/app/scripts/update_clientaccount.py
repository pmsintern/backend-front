import sys

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.api.deps import pms_session
from app.models.deal_allocation import ClientAccount
from app import crud

def clientaccount_data(db: Session):
    try:
        print("Start of clientaccount cron...")
        print("Updating clientaccount data...")
        db.execute(text("TRUNCATE TABLE clientaccount RESTART IDENTITY;"))

        clientaccount_query = "SELECT BACKOFFICECODEEQUITY, CLIENT_CODE, \
            pan_no, ClientName, B.STATUS_DESC, A.POOLACCOUNT AS POOL, C.SCHEMENAME, \
            NSEPARTICIPANTCODE, custbrokacno, country, NRIType FROM [dbo].[HDR_CLIENT] A\
            INNER JOIN [HDR_Client_Status] B ON A.status_code = B.status_code \
            INNER JOIN [HDR_Scheme] C ON A.SCHEMECODE = C.SCHEMECODE \
            WHERE ACTIVE = 'A' AND SubBrokerCode IS NOT NULL AND A.CLIENTNAME NOT LIKE '%CLOSE%' and \
            schemename <> 'PMS ADVISORY' ORDER BY C.SCHEMENAME;"
        clientaccount_data = pms_session.execute(text(clientaccount_query))
        clientaccount_in = []
        for client in clientaccount_data:
            category_name = client[4]
            strategy_name = client[6]
            custodian_code = client[7][:4]
            if custodian_code == "HDFC":
                custodian_id = 1
            else:
                custodian_id = 2
            category_id = crud.category.get_by_kwargs(db, {'category_name': category_name}).id
            strategy_id = crud.strategy.get_by_kwargs(db, {'strategy_name': strategy_name}).id
            custodian_id = crud.custodian.get_by_kwargs(db, {'id': custodian_id}).id
            clientaccount_in.append(ClientAccount(bo_code=str(client[0]).strip(), client_code=client[1], client_pan=str(client[2]).strip(),\
                                    client_name=str(client[3]).strip(), category_id=category_id, pool= client[5], strategy_id=strategy_id,\
                                    custodian_id= custodian_id, cp_code= client[7], cpbo_code= client[8], 
                                    country= client[9].upper() if client[9] is not None else client[9],
                                    nri_type=client[10]))
        db.bulk_save_objects(clientaccount_in)
        db.commit()
        print("clientaccount table updated successfully.")
    except Exception as e:
        db.rollback()
        print(f"Traceback {type(e).__name__}: {e}, File {__file__}, Error on line {sys.exc_info()[-1].tb_lineno}\n")
        raise e
    finally:
        print("End of clientaccount cron !")
        db.close()
        pms_session.close()

