from sqlalchemy import Column, Integer, String, Float, Boolean, Text, JSON
from datetime import datetime
from app.core.database import Base


class SystemConfig(Base):
    """系统配置表"""
    __tablename__ = "system_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)
    value = Column(Text)
    description = Column(String(255))
    updated_at = Column(String(50), default=lambda: datetime.utcnow().isoformat())


class NotificationConfig(Base):
    """通知配置表"""
    __tablename__ = "notification_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(20), comment="通知类型: email/webhook")
    is_enabled = Column(Boolean, default=True)
    config = Column(JSON, comment="配置详情")
    created_at = Column(String(50), default=lambda: datetime.utcnow().isoformat())
