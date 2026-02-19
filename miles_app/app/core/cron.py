from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore

from fastapi.encoders import jsonable_encoder
from app import crud
from app.api.deps import db_session
from app.core.config import settings

from app.scripts.update_clientaccount import clientaccount_data

def background_cron(run: bool = False):
    jobstore = {
        'default': SQLAlchemyJobStore(url=settings.SQLALCHEMY_DATABASE_URI.replace(settings.DB_ENGINE, settings.DB_ENGINE_LIB))
        }
    sched = BackgroundScheduler(jobstore)

    sched.add_job(clientaccount_data, 'cron', day_of_week= 'mon-fri', hour= 3, minute= 1, id='clientaccount_cron', args=[db_session])

    return sched

if __name__ == "__main__":
    print("Running it as a script.")
