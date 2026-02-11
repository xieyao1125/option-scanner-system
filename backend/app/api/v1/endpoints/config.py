from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.config import SystemConfig, NotificationConfig
from app.schemas.config import (
    SystemConfigResponse, 
    NotificationConfigBase,
    NotificationConfigResponse
)

router = APIRouter()


@router.get("/system", response_model=List[SystemConfigResponse])
def get_system_configs(db: Session = Depends(get_db)):
    """获取系统配置"""
    configs = db.query(SystemConfig).all()
    return configs


@router.put("/system/{key}")
def update_system_config(
    key: str,
    value: str,
    db: Session = Depends(get_db)
):
    """更新系统配置"""
    config = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    
    if config:
        config.value = value
    else:
        config = SystemConfig(key=key, value=value)
        db.add(config)
    
    db.commit()
    db.refresh(config)
    return config


@router.get("/notifications", response_model=List[NotificationConfigResponse])
def get_notification_configs(db: Session = Depends(get_db)):
    """获取通知配置"""
    configs = db.query(NotificationConfig).all()
    return configs


@router.post("/notifications", response_model=NotificationConfigResponse)
def create_notification_config(
    config: NotificationConfigBase,
    db: Session = Depends(get_db)
):
    """创建通知配置"""
    db_config = NotificationConfig(**config.dict())
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config


@router.put("/notifications/{config_id}")
def update_notification_config(
    config_id: int,
    config: NotificationConfigBase,
    db: Session = Depends(get_db)
):
    """更新通知配置"""
    db_config = db.query(NotificationConfig)\
        .filter(NotificationConfig.id == config_id)\
        .first()
    
    if not db_config:
        raise HTTPException(status_code=404, detail="Config not found")
    
    for key, value in config.dict().items():
        setattr(db_config, key, value)
    
    db.commit()
    db.refresh(db_config)
    return db_config


@router.delete("/notifications/{config_id}")
def delete_notification_config(config_id: int, db: Session = Depends(get_db)):
    """删除通知配置"""
    config = db.query(NotificationConfig)\
        .filter(NotificationConfig.id == config_id)\
        .first()
    
    if not config:
        raise HTTPException(status_code=404, detail="Config not found")
    
    db.delete(config)
    db.commit()
    return {"message": "Config deleted"}
