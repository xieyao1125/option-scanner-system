"""
分析模型 Schema
"""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class AnalysisModelBase(BaseModel):
    """分析模型基础 Schema"""
    name: str = Field(..., description="模型名称")
    description: Optional[str] = Field(None, description="模型描述")
    parameters: Dict[str, Any] = Field(..., description="模型参数配置")
    weights: Dict[str, float] = Field(..., description="参数权重配置")
    is_active: bool = Field(True, description="是否启用")


class AnalysisModelCreate(AnalysisModelBase):
    """创建分析模型 Schema"""
    pass


class AnalysisModelUpdate(BaseModel):
    """更新分析模型 Schema"""
    name: Optional[str] = None
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    weights: Optional[Dict[str, float]] = None
    is_active: Optional[bool] = None


class AnalysisModelResponse(AnalysisModelBase):
    """分析模型响应 Schema"""
    id: int
    user_id: Optional[int]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ModelAnalysisRequest(BaseModel):
    """模型分析请求 Schema"""
    model_id: int = Field(..., description="模型ID")
    symbol: str = Field(..., description="股票代码")


class ModelAnalysisResponse(BaseModel):
    """模型分析响应 Schema"""
    score: float = Field(..., description="评分 (0-10)")
    recommendation: str = Field(..., description="建议")
    details: Dict[str, Any] = Field(..., description="详细分析结果")
