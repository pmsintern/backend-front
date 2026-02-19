from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Float, Time
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base_class import Base

from .derivative import *
##### Equity Tables #####

##### Equity Master Tables #####
class ExgTypeMaster(Base):
    id = Column(Integer, primary_key=True, index=True)
    exchange_type = Column(String, unique=True, index=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    equity_exchange = relationship("EquityExgAndSer", back_populates="exchange")

class SeriesTypeMaster(Base):
    id = Column(Integer, primary_key=True, index=True)
    series_type = Column(String, unique=True, index=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    equity_exchange = relationship("EquityExgAndSer", back_populates="series")

##### Equity Functional Tables #####
class EquitySymDaily(Base):
    id = Column(Integer, primary_key=True, index=True)
    trade_date = Column(DateTime, default=datetime.now)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    symbol_type_id = Column(Integer, ForeignKey("symtypemaster.id"))

    symbol = relationship("SymTypeMaster",back_populates="equity_symbol")
    equity_exchange = relationship("EquityExgAndSer",back_populates="equity_symbol")
    equity_bhav = relationship("EquityDailyBhav",back_populates="equity_symbol")

class EquityExgAndSer(Base):
    id = Column(Integer, primary_key=True, index=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    exchange_type_id = Column(Integer, ForeignKey("exgtypemaster.id"))
    series_type_id = Column(Integer, ForeignKey("seriestypemaster.id"))
    eq_sym_id = Column(Integer, ForeignKey("equitysymdaily.id"))

    exchange = relationship("ExgTypeMaster",back_populates="equity_exchange")
    series = relationship("SeriesTypeMaster",back_populates="equity_exchange")
    equity_symbol = relationship("EquitySymDaily",back_populates="equity_exchange")
    equity_bhav = relationship("EquityDailyBhav",back_populates="equity_exchange")


class EquityDailyBhav(Base):
    id = Column(Integer, primary_key=True, index=True)
    trade_time = Column(Time, default=datetime.now)
    open_pr = Column(Float, default="0")
    high_pr = Column(Float, default="0")
    low_pr = Column(Float, default="0")
    close_pr = Column(Float, default="0")
    last_pr = Column(Float, default="0")
    prev_close_pr = Column(Float, default="0")
    ttl_trd_qty = Column(Integer, default="0")
    ttl_trd_val = Column(Float, default="0")
    ttl_trades = Column(Integer, default="0")
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    eq_sym_id = Column(Integer, ForeignKey("equitysymdaily.id"))
    eq_es_id = Column(Integer, ForeignKey("equityexgandser.id"))

    equity_symbol = relationship("EquitySymDaily",back_populates="equity_bhav")
    equity_exchange = relationship("EquityExgAndSer",back_populates="equity_bhav")
