from pydantic import BaseModel, EmailStr
from typing import Optional, List


class SystemConfigBase(BaseModel):
    key: str
    value: str
    description: Optional[str] = None


class SystemConfigResponse(SystemConfigBase):
    id: int
    updated_at: str
    
    class Config:
        from_attributes = True


class NotificationConfigBase(BaseModel):
    type: str
    is_enabled: bool = True
    config: dict


class NotificationConfigResponse(NotificationConfigBase):
    id: int
    created_at: str
    
    class Config:
        from_attributes = True


class EmailNotificationConfig(BaseModel):
    recipients: List[EmailStr]
    subject_prefix: str = "[Option Scanner]"


class WebhookNotificationConfig(BaseModel):
    url: str
    method: str = "POST"
    headers: Optional[dict] = None
