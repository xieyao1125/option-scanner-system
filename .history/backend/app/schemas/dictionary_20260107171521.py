"""
字典数据的 Pydantic Schema
"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class DictionaryBase(BaseModel):
    """字典基础 Schema"""
    category: str = Field(..., description="字典类别")
    code: int = Field(..., description="代码/ID")
    name: str = Field(..., description="名称")
    description: Optional[str] = Field(None, description="描述")
    applicable_types: Optional[str] = Field(None, description="适用的标的类型")
    protobuf_name: Optional[str] = Field(None, description="Protobuf 枚举名称")
    is_active: bool = Field(True, description="是否启用")
    sort_order: int = Field(0, description="排序顺序")


class DictionaryCreate(DictionaryBase):
    """创建字典 Schema"""
    pass


class DictionaryUpdate(BaseModel):
    """更新字典 Schema"""
    name: Optional[str] = None
    description: Optional[str] = None
    applicable_types: Optional[str] = None
    protobuf_name: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class DictionaryResponse(DictionaryBase):
    """字典响应 Schema"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DictionaryQuery(BaseModel):
    """字典查询 Schema"""
    category: Optional[str] = Field(None, description="字典类别")
    code: Optional[int] = Field(None, description="代码/ID")
    name: Optional[str] = Field(None, description="名称（模糊查询）")
    is_active: Optional[bool] = Field(None, description="是否启用")
