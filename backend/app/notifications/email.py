"""SMTP Email notification adapter."""

import smtplib
from email.message import EmailMessage

from app.core.config import get_settings
from app.notifications.base import NotificationChannel


class EmailNotifier(NotificationChannel):
    name = "email"

    def __init__(self) -> None:
        s = get_settings()
        self.host = s.smtp_host.strip()
        self.port = s.smtp_port
        self.user = s.smtp_user.strip()
        self.password = s.smtp_password.strip()
        self.sender = s.smtp_from

    def is_configured(self) -> bool:
        return bool(self.host and self.user and self.password)

    async def send(self, recipient: str, title: str, message: str) -> dict:
        if not self.is_configured():
            return {"channel": self.name, "sent": False, "status": "unconfigured"}
        msg = EmailMessage()
        msg["Subject"] = title
        msg["From"] = self.sender
        msg["To"] = recipient
        msg.set_content(message)
        with smtplib.SMTP(self.host, self.port, timeout=10) as smtp:
            smtp.starttls()
            smtp.login(self.user, self.password)
            smtp.send_message(msg)
        return {"channel": self.name, "sent": True, "status": "delivered"}
