"""
分析模型数据模型
"""
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean, JSON
from sqlalchemy.sql import func
from app.core.database import Base


class AnalysisModel(Base):
    """分析模型表"""
    
    __tablename__ = "analysis_models"
    
    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    name = Column(String(100), nullable=False, comment="模型名称")
    description = Column(Text, comment="模型描述")
    parameters = Column(JSON, nullable=False, comment="模型参数配置")
    weights = Column(JSON, nullable=False, comment="参数权重配置")
    is_active = Column(Boolean, default=True, comment="是否启用")
    user_id = Column(Integer, comment="用户ID")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    def __repr__(self):
        return f"<AnalysisModel(id={self.id}, name={self.name})>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
            "weights": self.weights,
            "is_active": self.is_active,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
