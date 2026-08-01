"""Custom aiogram filter that restricts a handler to configured admins."""
from __future__ import annotations

from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery, Message

from app.config import get_settings

settings = get_settings()


class IsAdmin(BaseFilter):
    """Allows the update to pass only if it comes from a known admin ID."""

    async def __call__(self, event: Message | CallbackQuery) -> bool:
        user = event.from_user
        if user is None:
            return False
        return user.id in settings.admin_ids
