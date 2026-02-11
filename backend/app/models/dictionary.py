"""
行情命名词典数据模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.sql import func
from app.core.database import Base


class Dictionary(Base):
    """字典表 - 存储所有行情相关的枚举和常量定义"""
    
    __tablename__ = "dictionaries"
    
    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    category = Column(String(50), nullable=False, index=True, comment="字典类别")
    code = Column(Integer, nullable=False, index=True, comment="代码/ID")
    name = Column(String(100), nullable=False, comment="名称")
    description = Column(String(500), comment="描述")
    applicable_types = Column(String(200), comment="适用的标的类型")
    protobuf_name = Column(String(100), comment="Protobuf 枚举名称")
    is_active = Column(Boolean, default=True, comment="是否启用")
    sort_order = Column(Integer, default=0, comment="排序顺序")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    def __repr__(self):
        return f"<Dictionary(category={self.category}, code={self.code}, name={self.name})>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "category": self.category,
            "code": self.code,
            "name": self.name,
            "description": self.description,
            "applicable_types": self.applicable_types,
            "protobuf_name": self.protobuf_name,
            "is_active": self.is_active,
            "sort_order": self.sort_order,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
