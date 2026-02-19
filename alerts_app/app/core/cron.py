from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore

from fastapi.encoders import jsonable_encoder
from app import crud
from app.api.deps import db_session
from app.core.config import settings

from app.scripts.crossholding_api import cross_api_data
from app.scripts.meonclient_api import meon_api_data

def background_cron(run: bool = False):
    # try:
    jobstore = {
        'default': SQLAlchemyJobStore(url=settings.SQLALCHEMY_DATABASE_URI.replace(settings.DB_ENGINE, settings.DB_ENGINE_LIB))
        }
    sched = BackgroundScheduler(jobstore)


    holding_cron_param = crud.triggerparameter.get_by_kwargs(db_session, jsonable_encoder({'job_id':'holding_cron'}))
    client_cron_param = crud.triggerparameter.get_by_kwargs(db_session, jsonable_encoder({'job_id':'client_cron'}))

    # sched.add_job(cross_api_data, 'cron', day_of_week= 'mon-fri', hour= 18, minute= 30, id='holding_cron')
    # sched.add_job(meon_api_data, 'cron', day_of_week= 'mon-fri', hour= 20, minute= 30, id='client_cron')
    if holding_cron_param:
        # print(holding_cron_param)
        sched.add_job(cross_api_data, 'cron', day_of_week= holding_cron_param.day_of_week, hour= holding_cron_param.hour, \
                    minute= holding_cron_param.minute, id= holding_cron_param.job_id, args=[db_session])
    if client_cron_param:
        # print(client_cron_param)
        sched.add_job(meon_api_data, 'cron', day_of_week= client_cron_param.day_of_week, hour= client_cron_param.hour, \
                    minute= client_cron_param.minute, id= client_cron_param.job_id, args=[db_session])
    # except Exception as e:
    #     print("This error occures on initial strat-up because we are calling db")
    #     print(e)

    # sched.start(paused=run)

    return sched

if __name__ == "__main__":
    print("Running it as a script.")