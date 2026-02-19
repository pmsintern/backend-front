from typing import Any, List, Tuple
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, UploadFile, Query
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app import crud, models, schemas
from app.api import deps
from app.api.deps import db_session
from app.utils.gupshup import send_whatapp_msg


router = APIRouter()

from enum import Enum


def get_templates(db: Session) -> Enum:
    templates_list = db.query(models.MessageTemplate.template_name)\
        .filter(models.MessageTemplate.active == True).all()
    templates_dict = {x[0]: x[0] for x in templates_list}
    # print(templates_dict)
    templates_enum = Enum('Templates', dict(templates_dict))
    # print(list(templates_enum))
    return templates_enum

templates_choise = get_templates(db= db_session)

# Message Template
@router.get("/templates", response_model=List[schemas.MessageTemplate])
async def read_templates(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve templates.
    """
    templates = crud.messagetemplate.get_multi(db, skip=skip, limit=limit)
    return templates


@router.post("/template", response_model=schemas.MessageTemplate)
async def create_template(
    *,
    db: Session = Depends(deps.get_db),
    template_in: schemas.MessageTemplateCreate,
) -> Any:
    """
    Create new template.
    """
    global templates_choise
    template_in_data = jsonable_encoder(template_in)
    template = crud.messagetemplate.get_by_kwargs(db, template_in_data)
    if template:
        raise HTTPException(
            status_code=400,
            detail="The template already exists in the system.",
        )
    template = crud.messagetemplate.create(db=db, obj_in=template_in)
    templates_choise = get_templates(db= db)
    return template


@router.put("/template/{id}", response_model=schemas.MessageTemplate)
async def update_template(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    template_in: schemas.MessageTemplateUpdate,
) -> Any:
    """
    Update an template.
    """
    global templates_choise
    template = crud.messagetemplate.get(db=db, id=id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    template = crud.messagetemplate.update(db=db, db_obj=template, obj_in=template_in)
    templates_choise = get_templates(db= db)
    return template


@router.get("/template/{id}", response_model=schemas.MessageTemplate)
async def read_template(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get template by ID.
    """
    template = crud.messagetemplate.get(db=db, id=id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return template


@router.delete("/template/{id}", response_model=schemas.MessageTemplate)
async def delete_template(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Delete an template.
    """
    template = crud.messagetemplate.get(db=db, id=id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    template = crud.messagetemplate.remove(db=db, id=id)
    return template


# Research Alerts
@router.get("", response_model=List[schemas.ResearchAlert])
async def read_research_alerts(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve research alerts.
    """
    research_alerts = crud.researchalert.get_multi(db, skip=skip, limit=limit)
    return research_alerts


@router.post("", response_model=schemas.ResearchAlert)
async def create_research_alert(
    *,
    db: Session = Depends(deps.get_db),
    send2_file: UploadFile,
    msg_template: templates_choise,
) -> Any:
    """
    Create new research alert.
    """
    df = pd.read_csv(send2_file.file)
    no_list = list(map(str, df['Mobile No'].tolist()))
    filter_no = []
    for x in no_list:
        if len(x) >= 10:
            filter_no.append(x[:10])
    send_2_list = list(map(lambda x:'91'+x, filter_no))
    send_to = ','.join(send_2_list)
    print(send_to)
    df.dropna(subset=['Content'],inplace=True)
    content = list(map(str, df['Content'].tolist()))
    print(content)
    template_inst = crud.messagetemplate.get_by_kwargs(db, {"template_name" : msg_template.value})
    resp = send_whatapp_msg(send_to= send_to, template_body= template_inst.template_body,content= content,\
                     template_header= template_inst.template_header, template_footer = template_inst.template_footer)
    research_alert_in = schemas.ResearchAlertCreate(send_to= send_to, msg_template_id= template_inst.id, api_resp= resp.text)
    research_alert = crud.researchalert.create(db=db, obj_in=research_alert_in)
    return research_alert


@router.get("/{id}", response_model=schemas.ResearchAlert)
async def read_research_alert(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get research alert by ID.
    """
    research_alert = crud.researchalert.get(db=db, id=id)
    if not research_alert:
        raise HTTPException(status_code=404, detail="Template not found")
    # if not crud.user.is_superuser(current_user) and (item.owner_id != current_user.id):
    #     raise HTTPException(status_code=400, detail="Not enough permissions")
    return research_alert