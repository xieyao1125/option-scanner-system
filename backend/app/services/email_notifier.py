import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from app.core.config import settings
from app.core.logger import logger


class EmailNotifier:
    """邮件通知模块"""
    
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM
    
    def send_email(
        self, 
        recipients: List[str], 
        subject: str, 
        body: str,
        html: bool = False
    ) -> bool:
        """发送邮件"""
        try:
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = subject
            
            if html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent to {recipients}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    def send_option_alert(self, recipients: List[str], options: List[dict]) -> bool:
        """发送期权提醒邮件"""
        subject = "[Option Scanner] 新的期权候选"
        
        body = "发现以下高性价比期权:\n\n"
        for i, opt in enumerate(options, 1):
            body += f"{i}. {opt.get('symbol')}\n"
            body += f"   标的: {opt.get('underlying_symbol')}\n"
            body += f"   行权价: ${opt.get('strike_price')}\n"
            body += f"   到期日: {opt.get('expiry_date')}\n"
            body += f"   评分: {opt.get('score')}\n"
            body += f"   Delta: {opt.get('delta')}\n"
            body += f"   IV: {opt.get('implied_volatility')}\n\n"
        
        return self.send_email(recipients, subject, body)


email_notifier = EmailNotifier()
