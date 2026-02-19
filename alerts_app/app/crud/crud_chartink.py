from app.crud.base import CRUDBase
from app.models.chartink import ChartinkAlert, MessageTemplate, ResearchAlert
from app.schemas.chartink import  ChartinkAlrtCreate, ChartinkAlrtUpdate, MessageTemplateCreate, MessageTemplateUpdate, \
                                    ResearchAlertCreate, ResearchAlertUpdate


class CRUDChartinkAlert(CRUDBase[ChartinkAlert, ChartinkAlrtCreate, ChartinkAlrtUpdate]):
    pass

class CRUDMessageTemplate(CRUDBase[MessageTemplate, MessageTemplateCreate, MessageTemplateUpdate]):
    pass

class CRUDResearchAlert(CRUDBase[ResearchAlert, ResearchAlertCreate, ResearchAlertUpdate]):
    pass


chartinkalert = CRUDChartinkAlert(ChartinkAlert)
messagetemplate = CRUDMessageTemplate(MessageTemplate)
researchalert = CRUDResearchAlert(ResearchAlert)