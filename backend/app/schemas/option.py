from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class OptionBase(BaseModel):
    symbol: str
    underlying_symbol: str
    option_type: str
    strike_price: float
    expiry_date: datetime
    dte: int


class OptionSnapshotResponse(OptionBase):
    id: int
    last_price: float
    volume: float
    open_interest: float
    implied_volatility: Optional[float] = None
    delta: Optional[float] = None
    gamma: Optional[float] = None
    theta: Optional[float] = None
    vega: Optional[float] = None
    score: Optional[float] = None
    snapshot_time: datetime
    
    class Config:
        from_attributes = True


class OptionCandidateResponse(OptionBase):
    id: int
    last_price: float
    volume: float
    open_interest: float
    implied_volatility: Optional[float] = None
    iv_percentile: Optional[float] = None
    delta: Optional[float] = None
    score: float
    trigger_reason: Optional[str] = None
    is_notified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class OptionFilterRequest(BaseModel):
    symbols: list[str]
    min_dte: int = 45
    max_dte: int = 75
    min_delta: float = 0.30
    max_delta: float = 0.45
    min_volume: float = 100
    min_open_interest: float = 500
    option_type: str = "Call"
