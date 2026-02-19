from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base_class import Base

class User(Base):
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique= True, index= True)
    email = Column(String, unique= True, index= True)
    password = Column(String)
    first_name = Column(String, nullable= True)
    last_name = Column(String, nullable= True)
    active = Column(Boolean, default=True)
    # is_staff = Column(Boolean, default=False)
    is_superuser = Column(Boolean, default=False)
    # date_joined = Column(DateTime)
    # last_login = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    