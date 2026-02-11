"""
策略数据模式
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime


class StrategyBase(BaseModel):
    """策略基础模式"""
    name: str = Field(..., description="策略名称", min_length=1, max_length=255)
    code: str = Field(..., description="策略代码", min_length=1)
    description: Optional[str] = Field(None, description="策略描述")


class StrategyCreate(StrategyBase):
    """创建策略"""
    pass


class StrategyUpdate(StrategyBase):
    """更新策略"""
    pass


class StrategyResponse(StrategyBase):
    """策略响应"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StrategyListResponse(BaseModel):
    """策略列表响应"""
    total: int
    items: list[StrategyResponse]


class StrategyExecuteRequest(BaseModel):
    """策略执行请求"""
    strategy_id: int = Field(..., description="策略ID")
    context: dict = Field(..., description="执行上下文")


class StrategyExecuteResponse(BaseModel):
    """策略执行响应"""
    signal: Literal["BUY", "SELL", "HOLD"] = Field(..., description="交易信号")
    msg: str = Field(..., description="信号说明")
    success: bool = Field(True, description="执行是否成功")
    error: Optional[str] = Field(None, description="错误信息")
