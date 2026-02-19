import sys
from app.scripts.prestart import db_connection, db_creation, user_creation, run_migrations
from app.db.init_db import init_db
from app.api.deps import db_session

try:
    con = db_connection()
    db, db_exists = db_creation(con)
    alert_con = db_connection(dbname = True)
    user_creation(con = alert_con, db_name= db)
    print("Running migrations...")
    run_migrations()
    print("Application pre-startup setup complete.")

    init_db(db= db_session)
except Exception as e:
    con.rollback()
    alert_con.rollback()
    db_session.rollback()
    exception_template = f"Traceback {type(e).__name__}: {e}, File {__file__}, Error on line {sys.exc_info()[-1].tb_lineno}\n"
    print(exception_template)
    raise e
finally:
    con.close()
    alert_con.close()
    db_session.close()


from app.scripts.crossholding_api import cross_api_data
from app.scripts.meonclient_api import meon_api_data

# from app.core.cron import background_cron

# print("Running Cross API !")
# cross_api_data(db_session)
# print("Running Meon API !")
# meon_api_data(db_session)

# sched = background_cron()
# if sched.running:
#     print("Running Scheduler")
# sched.resume()
