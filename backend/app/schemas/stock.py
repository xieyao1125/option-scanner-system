from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class StockBase(BaseModel):
    symbol: str
    name: Optional[str] = None
    is_active: bool = True


class StockCreate(StockBase):
    pass


class StockResponse(StockBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class StockPriceResponse(BaseModel):
    symbol: str
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    ema_20: Optional[float] = None
    ema_30: Optional[float] = None
    
    class Config:
        from_attributes = True
