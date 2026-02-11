from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.core.config import settings
from app.core.logger import logger
from app.services.scanner_service import scanner_service


class SchedulerService:
    """定时任务服务"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.is_running = False
    
    def start(self):
        """启动定时任务"""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        # 添加定时扫描任务
        self.scheduler.add_job(
            self._scan_job,
            trigger=IntervalTrigger(minutes=settings.SCAN_INTERVAL_MINUTES),
            id='option_scan',
            name='Option Scanner Job',
            replace_existing=True
        )
        
        self.scheduler.start()
        self.is_running = True
        logger.info(f"Scheduler started with interval: {settings.SCAN_INTERVAL_MINUTES} minutes")
    
    def shutdown(self):
        """关闭定时任务"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            self.is_running = False
            logger.info("Scheduler stopped")
    
    async def _scan_job(self):
        """扫描任务"""
        try:
            logger.info("Starting scheduled option scan...")
            # 这里会调用扫描服务
            # 实际实现需要从数据库获取监控的股票列表
            # await scanner_service.scan_and_notify()
            logger.info("Scheduled scan completed")
        except Exception as e:
            logger.error(f"Scheduled scan failed: {e}", exc_info=True)


scheduler_service = SchedulerService()
