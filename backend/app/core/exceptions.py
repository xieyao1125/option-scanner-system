from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from app.core.logger import logger


class BaseAPIException(HTTPException):
    """基础 API 异常"""
    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class LongbridgeAPIException(BaseAPIException):
    """长桥 API 异常"""
    def __init__(self, detail: str):
        super().__init__(status_code=502, detail=f"Longbridge API Error: {detail}")


class DatabaseException(BaseAPIException):
    """数据库异常"""
    def __init__(self, detail: str):
        super().__init__(status_code=500, detail=f"Database Error: {detail}")


async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理器"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )
