from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Time, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base_class import Base

class TriggerParameters(Base):
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, index=True)
    year = Column(String, nullable=True)
    month = Column(String, nullable=True)
    day_of_week = Column(String, nullable=True)
    day = Column(String, nullable=True)
    hour = Column(String, nullable=True)
    minute = Column(String, nullable=True)
    seconds = Column(String, nullable=True)
    run_date = Column(String, nullable=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)