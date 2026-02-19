from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Time, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base_class import Base

class ClientDetail(Base):
    id = Column(Integer, primary_key=True, index=True)
    UCC = Column(String, index=True)
    applicant_name = Column(String)
    applicant_pan = Column(String)
    mobile = Column(String)
    email = Column(String)
    CDSL_client_id = Column(String, index=True, nullable=True)
    NSDL_client_id = Column(String, index=True, nullable=True)
    branch_name = Column(String)
    client_status = Column(String)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class ClientHoldings(Base):
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(String)
    UCC = Column(String, index=True)
    isin_code = Column(String, index=True)
    free_qty = Column(Integer)
    pledge_qty = Column(Integer)
    demat_qty = Column(Integer)
    lockin_qty = Column(Integer)
    remat_qty = Column(Integer)
    total_qty = Column(Integer)
    closing_price = Column(Float, default="0")
    total_val = Column(Float, default="0")
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)