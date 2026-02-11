"""
配置模块
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)


class Settings:
    """应用配置"""
    
    # 应用配置
    APP_NAME: str = os.getenv("APP_NAME", "Option Scanner System")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    API_PREFIX: str = os.getenv("API_PREFIX", "/api/v1")
    
    # 数据库配置
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:password@localhost:3306/option_scanner"
    )
    DB_ECHO: bool = os.getenv("DB_ECHO", "False").lower() == "true"
    
    # 长桥 API 配置
    LONGBRIDGE_APP_KEY: str = os.getenv("LONGBRIDGE_APP_KEY", "")
    LONGBRIDGE_APP_SECRET: str = os.getenv("LONGBRIDGE_APP_SECRET", "")
    LONGBRIDGE_ACCESS_TOKEN: str = os.getenv("LONGBRIDGE_ACCESS_TOKEN", "")
    LONGBRIDGE_API_BASE_URL: str = os.getenv(
        "LONGBRIDGE_API_BASE_URL",
        "https://openapi.longbridgeapp.com"
    )
    
    # Redis 配置
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "")
    
    # SMTP 邮件配置
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM: str = os.getenv("SMTP_FROM", "")
    
    # Webhook 配置
    WEBHOOK_ENABLED: bool = os.getenv("WEBHOOK_ENABLED", "False").lower() == "true"
    WEBHOOK_URL: str = os.getenv("WEBHOOK_URL", "")
    
    # 定时任务配置
    SCHEDULER_ENABLED: bool = os.getenv("SCHEDULER_ENABLED", "True").lower() == "true"
    SCAN_INTERVAL_MINUTES: int = int(os.getenv("SCAN_INTERVAL_MINUTES", "15"))
    
    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/app.log")


settings = Settings()
