from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Float, Time
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base_class import Base

from .equity import *

##### Comman Master Tables #####
class SymTypeMaster(Base):
    id = Column(Integer, primary_key=True, index=True)
    symbol_type = Column(String, unique=True, index=True)
    isin = Column(String, unique=True, index=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    derivative_instrument = relationship("DerivativeInstrDaily", back_populates="symbol")
    equity_symbol = relationship("EquitySymDaily", back_populates="symbol")


##### Derivatives Tables #####

##### Derivatives Master Tables #####
class InstrTypeMaster(Base):
    id = Column(Integer, primary_key=True, index=True)
    instrument_type = Column(String, unique=True, index=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    derivative_instrument = relationship("DerivativeInstrDaily", back_populates="instrument")

    def payload(self):
        return {"instrument_type": self.instrument_type}

class OptTypeMaster(Base):
    id = Column(Integer, primary_key=True, index=True)
    option_type = Column(String, unique=True, index=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    derivative_option = relationship("DerivativeOpt",back_populates="option")


##### Derivatives Functional Tables #####
class DerivativeInstrDaily(Base):
    id = Column(Integer, primary_key=True, index=True)
    expiry_date = Column(DateTime, nullable=True)
    trade_date = Column(DateTime, default=datetime.now)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    instrument_type_id = Column(Integer, ForeignKey("instrtypemaster.id"))
    symbol_type_id = Column(Integer, ForeignKey("symtypemaster.id"))

    instrument = relationship("InstrTypeMaster",back_populates="derivative_instrument")
    symbol = relationship("SymTypeMaster",back_populates="derivative_instrument")
    derivative_option = relationship("DerivativeOpt",back_populates="derivative_instrument")
    derivative_bhav= relationship("DerivativeDailyBhav",back_populates="derivative_instrument")


class DerivativeOpt(Base):
    id = Column(Integer, primary_key=True, index=True)
    strike_price = Column(Float, default="0")
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    option_type_id = Column(Integer, ForeignKey("opttypemaster.id"), nullable=True)
    der_instr_id = Column(Integer, ForeignKey("derivativeinstrdaily.id"))

    option = relationship("OptTypeMaster",back_populates="derivative_option")
    derivative_instrument = relationship("DerivativeInstrDaily",back_populates="derivative_option")
    derivative_bhav = relationship("DerivativeDailyBhav",back_populates="derivative_option")


class DerivativeDailyBhav(Base):
    id = Column(Integer, primary_key=True, index=True)
    trade_time = Column(Time, default=datetime.now)
    lot_size = Column(Integer, default="0")
    intial_margin = Column(Float, default="0")
    exposure_margin = Column(Float, default="0")
    total_margin = Column(Float, default="0")
    margin_pct = Column(Float, default="0")
    open_pr = Column(Float, default="0")
    high_pr = Column(Float, default="0")
    low_pr = Column(Float, default="0")
    close_pr = Column(Float, default="0")
    settle_pr = Column(Float, default="0")
    contracts = Column(Float, default="0")
    val_in_lakh = Column(Float, default="0")
    open_int = Column(Float, default="0")
    chg_in_oi = Column(Float, default="0")
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    der_instr_id = Column(Integer, ForeignKey("derivativeinstrdaily.id"))
    der_opt_id = Column(Integer, ForeignKey("derivativeopt.id"), nullable=True)

    derivative_instrument = relationship("DerivativeInstrDaily",back_populates="derivative_bhav")
    derivative_option = relationship("DerivativeOpt",back_populates="derivative_bhav")
