from typing import List, Dict
from sqlalchemy.orm import Session
from app.core.logger import logger
from app.models.config import NotificationConfig
from app.services.email_notifier import email_notifier
from app.services.webhook_notifier import webhook_notifier


class NotificationService:
    """通知服务统一管理"""
    
    async def send_notifications(
        self, 
        options: List[Dict],
        db: Session,
        score_threshold: float = 70.0
    ) -> Dict:
        """发送通知"""
        result = {
            "email_sent": False,
            "webhook_sent": False,
            "errors": []
        }
        
        # 过滤高分期权
        high_score_options = [
            opt for opt in options 
            if opt.get('score', 0) >= score_threshold
        ]
        
        if not high_score_options:
            logger.info("No options meet the score threshold")
            return result
        
        # 获取通知配置
        configs = db.query(NotificationConfig).filter(
            NotificationConfig.is_enabled == True
        ).all()
        
        for config in configs:
            try:
                if config.type == "email":
                    recipients = config.config.get('recipients', [])
                    if recipients:
                        success = email_notifier.send_option_alert(
                            recipients, 
                            high_score_options
                        )
                        result['email_sent'] = success
                
                elif config.type == "webhook":
                    webhook_url = config.config.get('url')
                    if webhook_url:
                        success = await webhook_notifier.send_webhook(
                            {"options": high_score_options},
                            url=webhook_url
                        )
                        result['webhook_sent'] = success
            
            except Exception as e:
                error_msg = f"Failed to send {config.type} notification: {e}"
                logger.error(error_msg)
                result['errors'].append(error_msg)
        
        return result
    
    def should_notify(self, option: Dict, threshold: float = 70.0) -> bool:
        """判断是否应该发送通知"""
        score = option.get('score', 0)
        is_notified = option.get('is_notified', False)
        
        return score >= threshold and not is_notified


notification_service = NotificationService()
