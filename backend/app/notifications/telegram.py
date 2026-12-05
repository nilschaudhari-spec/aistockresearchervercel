"""Telegram Bot notification adapter."""

import httpx

from app.core.config import get_settings
from app.notifications.base import NotificationChannel


class TelegramNotifier(NotificationChannel):
    name = "telegram"

    def __init__(self) -> None:
        s = get_settings()
        self.bot_token = s.telegram_bot_token.strip()
        self.chat_id = s.telegram_chat_id.strip()

    def is_configured(self) -> bool:
        return bool(self.bot_token and self.chat_id)

    async def send(self, recipient: str, title: str, message: str) -> dict:
        if not self.is_configured():
            return {"channel": self.name, "sent": False, "status": "unconfigured"}
        chat = recipient or self.chat_id
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(url, json={"chat_id": chat, "text": f"{title}\n\n{message}"})
            resp.raise_for_status()
        return {"channel": self.name, "sent": True, "status": "delivered"}
