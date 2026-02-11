from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class WatchlistBase(BaseModel):
    symbol: str
    name_en: Optional[str] = None
    name_cn: Optional[str] = None


class WatchlistCreate(WatchlistBase):
    pass


class WatchlistResponse(WatchlistBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class StockSearchResult(BaseModel):
    """股票搜索结果"""
    symbol: str
    name_en: Optional[str] = None
    name_cn: Optional[str] = None
    last_price: str = "0"
    prev_close: str = "0"
    open: str = "0"
    overnight_price: str = "0"  # 夜盘价格
    is_watched: bool = False  # 是否已关注
