"""Business logic for verifying channel membership before config claims."""
from __future__ import annotations

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from app.config import get_settings
from app.utils.logger import logger

settings = get_settings()

_ALLOWED_STATUSES = {"member", "administrator", "creator"}


class MembershipService:
    """Checks whether a user is a member of the required channel."""

    def __init__(self, bot: Bot) -> None:
        self._bot = bot

    async def is_member(self, telegram_id: int) -> bool:
        channel = f"@{settings.required_channel}"
        try:
            member = await self._bot.get_chat_member(chat_id=channel, user_id=telegram_id)
            return member.status in _ALLOWED_STATUSES
        except TelegramAPIError as exc:
            logger.warning(f"Membership check failed for {telegram_id}: {exc}")
            return False
