from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Time, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base_class import Base

class ChartinkAlert(Base):
    id = Column(Integer, primary_key=True, index=True)
    stocks = Column(String)
    trigger_prices = Column(String)
    triggered_at = Column(String, index=True)
    scan_name = Column(String, nullable= True)
    scan_url = Column(String, nullable= True)
    alert_name = Column(String, nullable= True, index=True)
    webhook_url = Column(String, nullable= True)
    alert_status = Column(Text, nullable= True)
    error_alert_status = Column(Text, nullable= True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class MessageTemplate(Base):
    id = Column(Integer, primary_key=True, index=True)
    template_name = Column(String)
    template_header = Column(String, default= 'Deven Choksey | Research')
    template_body = Column(String)
    template_footer = Column(String, default= 'Deven Choksey')
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    research_alert = relationship("ResearchAlert",back_populates="msg_template")


class ResearchAlert(Base):
    id = Column(Integer, primary_key=True, index=True)
    send_to = Column(Text)
    api_resp = Column(Text, nullable= True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    msg_template_id = Column(Integer, ForeignKey("messagetemplate.id"))

    msg_template = relationship("MessageTemplate",back_populates="research_alert")