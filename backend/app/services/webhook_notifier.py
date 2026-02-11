import aiohttp
from typing import Dict, Optional
from app.core.config import settings
from app.core.logger import logger


class WebhookNotifier:
    """Webhook 通知模块"""
    
    def __init__(self):
        self.webhook_url = settings.WEBHOOK_URL
        self.enabled = settings.WEBHOOK_ENABLED
    
    async def send_webhook(
        self, 
        data: Dict, 
        url: Optional[str] = None,
        headers: Optional[Dict] = None
    ) -> bool:
        """发送 Webhook 通知"""
        if not self.enabled:
            logger.info("Webhook is disabled")
            return False
        
        target_url = url or self.webhook_url
        if not target_url:
            logger.warning("No webhook URL configured")
            return False
        
        default_headers = {"Content-Type": "application/json"}
        if headers:
            default_headers.update(headers)
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    target_url, 
                    json=data, 
                    headers=default_headers
                ) as response:
                    if response.status == 200:
                        logger.info(f"Webhook sent successfully to {target_url}")
                        return True
                    else:
                        logger.error(f"Webhook failed with status {response.status}")
                        return False
        
        except Exception as e:
            logger.error(f"Failed to send webhook: {e}")
            return False
    
    async def send_option_alert(self, options: list) -> bool:
        """发送期权提醒 Webhook"""
        data = {
            "msg_type": "text",
            "content": {
                "text": f"发现 {len(options)} 个新的期权候选"
            }
        }
        
        # 企业微信格式
        if "weixin" in (self.webhook_url or ""):
            data = {
                "msgtype": "text",
                "text": {
                    "content": f"[Option Scanner]\n发现 {len(options)} 个新的期权候选"
                }
            }
        
        # 飞书格式
        elif "feishu" in (self.webhook_url or ""):
            data = {
                "msg_type": "text",
                "content": {
                    "text": f"[Option Scanner]\n发现 {len(options)} 个新的期权候选"
                }
            }
        
        return await self.send_webhook(data)


webhook_notifier = WebhookNotifier()
