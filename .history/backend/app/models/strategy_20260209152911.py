"""
策略模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.core.database import Base


class Strategy(Base):
    """策略配置模型"""
    __tablename__ = "strategies"

    id = Column(Integer, primary_key=True, index=True, comment="策略ID")
    name = Column(String(255), nullable=False, index=True, comment="策略名称")
    code = Column(Text, nullable=False, comment="策略代码")
    description = Column(Text, comment="策略描述")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "code": self.code,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
