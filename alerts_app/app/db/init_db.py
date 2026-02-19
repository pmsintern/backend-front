from sqlalchemy.orm import Session
from app.models.chartink import MessageTemplate
from app.models.scheduler import TriggerParameters


def init_db(db: Session) -> None:
    # Write database initial queries.

    print("before inserting initial data")

    ##### Create a initial Gupshup Templates #####
    # init_templates_exists = db.query(MessageTemplate.id, MessageTemplate.template_name).filter(MessageTemplate.template_name\
    # .in_(['dividend_update','result_update_net_profit','result_update_revenue','gdp_update','wpi_update','cpi_update','iip_update'])).all()
    init_templates_exists = db.query(MessageTemplate.id).first()
    if not init_templates_exists:
        print("Initial templates doesn't exists\nCreating initial templates")
        template_in = [
            MessageTemplate(template_name= 'dividend_update', template_body= 'Stock+Update%3A%0A%0Acontent_1%0A%0ADividend+Declared%3A+INR+content_2+per+share%3B+content_3%25+Dividend+Yield'),
            MessageTemplate(template_name= 'result_update_net_profit', template_body= 'Stock+Update%3A+%0A%0Acontent_1+%0A%0ANet+Profit+INR+content_2+crore%3B+content_3+QoQ+%26+content_4+YoY'),
            MessageTemplate(template_name= 'result_update_revenue', template_body= 'Stock+Update%3A+%0A%0Acontent_1+%0A%0ARevenue+content_2%25+at+INR+content_3+crore+vs+content_4+crore+YoY'),
            MessageTemplate(template_name= 'gdp_update', template_body= 'Economic+Data+Update+%0A%0AIndia+GDP+on+YoY+grew+content_1%25+to+INR+content_2+from+content_3+Trillion.'),
            MessageTemplate(template_name= 'wpi_update', template_body= 'Economic+Data+Update+%0A%0AIndia+WPI+eases+to+content_1+from+content_2+last+year.'),
            MessageTemplate(template_name= 'cpi_update', template_body= 'Economic+Data+Update+%0A%0AIndia+CPI+eases+to+content_1+from+content_2+last+year.'),
            MessageTemplate(template_name= 'iip_update', template_body= 'Economic+Data+Update+%0A%0AIIP+grew+content_1%25+to+content_2+in+the+month+of+content_3.'),
            ]
        db.bulk_save_objects(template_in)
        db.commit()
    #############################

    ##### Create a initial cron #####
    init_schedulers_exists = db.query(TriggerParameters.id).first()
    if not init_schedulers_exists:
        print("Initial schedulers doesn't exists\nCreating initial schedulers")
        schedulers_in = [
            TriggerParameters(day_of_week= 'mon-fri', hour= '23', minute= '45', job_id='holding_cron'),
            TriggerParameters(day_of_week= 'mon-fri', hour= '1', minute= '15', job_id='client_cron')
        ]
        db.bulk_save_objects(schedulers_in)
        db.commit()
    #############################
            
    print("after inserting initial data")