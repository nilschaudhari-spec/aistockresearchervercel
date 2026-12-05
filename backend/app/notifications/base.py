"""Notification channel base interface."""

from abc import ABC, abstractmethod


class NotificationChannel(ABC):
    name: str = "base"

    @abstractmethod
    def is_configured(self) -> bool:
        """Return True if delivery credentials are configured."""

    @abstractmethod
    async def send(self, recipient: str, title: str, message: str) -> dict:
        """Deliver notification or report unconfigured status cleanly."""
