"""Android FCM push notification adapter."""

import httpx

from app.core.config import get_settings
from app.notifications.base import NotificationChannel


class PushNotifier(NotificationChannel):
    name = "push"

    def __init__(self) -> None:
        self.server_key = get_settings().fcm_server_key.strip()

    def is_configured(self) -> bool:
        return bool(self.server_key)

    async def send(self, recipient: str, title: str, message: str) -> dict:
        if not self.is_configured():
            return {"channel": self.name, "sent": False, "status": "unconfigured"}
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                "https://fcm.googleapis.com/fcm/send",
                headers={"Authorization": f"key={self.server_key}"},
                json={"to": recipient, "notification": {"title": title, "body": message}},
            )
            resp.raise_for_status()
        return {"channel": self.name, "sent": True, "status": "delivered"}
