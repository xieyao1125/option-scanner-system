from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text
from datetime import datetime
from app.core.database import Base


class OptionSnapshot(Base):
    """期权快照表"""
    __tablename__ = "option_snapshots"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(50), index=True, nullable=False, comment="期权代码")
    underlying_symbol = Column(String(20), index=True, nullable=False, comment="标的股票")
    option_type = Column(String(10), comment="期权类型 Call/Put")
    strike_price = Column(Float, comment="行权价")
    expiry_date = Column(DateTime, comment="到期日")
    dte = Column(Integer, comment="距到期天数")
    last_price = Column(Float, comment="最新价")
    bid = Column(Float, comment="买价")
    ask = Column(Float, comment="卖价")
    volume = Column(Float, comment="成交量")
    open_interest = Column(Float, comment="持仓量")
    implied_volatility = Column(Float, comment="隐含波动率")
    delta = Column(Float, comment="Delta")
    gamma = Column(Float, comment="Gamma")
    theta = Column(Float, comment="Theta")
    vega = Column(Float, comment="Vega")
    score = Column(Float, comment="评分")
    snapshot_time = Column(DateTime, index=True, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)


class OptionCandidate(Base):
    """期权候选表"""
    __tablename__ = "option_candidates"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(50), index=True, nullable=False)
    underlying_symbol = Column(String(20), index=True, nullable=False)
    option_type = Column(String(10))
    strike_price = Column(Float)
    expiry_date = Column(DateTime)
    dte = Column(Integer)
    last_price = Column(Float)
    volume = Column(Float)
    open_interest = Column(Float)
    implied_volatility = Column(Float)
    iv_percentile = Column(Float, comment="IV百分位")
    delta = Column(Float)
    score = Column(Float, comment="综合评分")
    trigger_reason = Column(Text, comment="触发原因")
    is_notified = Column(Boolean, default=False, comment="是否已通知")
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
