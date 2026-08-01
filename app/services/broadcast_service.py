"""Business logic for sending broadcast messages to all users."""
from __future__ import annotations

import asyncio

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter, TelegramAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.broadcast_repo import BroadcastRepository
from app.repositories.user_repo import UserRepository
from app.utils.logger import logger


class BroadcastService:
    """Sends a message to every registered user, handling FloodWait gracefully."""

    def __init__(self, session: AsyncSession, bot: Bot) -> None:
        self._session = session
        self._bot = bot
        self._users = UserRepository(session)
        self._logs = BroadcastRepository(session)

    async def broadcast_text(self, admin_telegram_id: int, text: str) -> tuple[int, int]:
        telegram_ids = await self._users.list_all_telegram_ids()
        log = await self._logs.create(admin_telegram_id, text, total=len(telegram_ids))

        success = 0
        failure = 0

        for telegram_id in telegram_ids:
            try:
                await self._bot.send_message(chat_id=telegram_id, text=text)
                success += 1
            except TelegramRetryAfter as exc:
                logger.warning(f"FloodWait {exc.retry_after}s, sleeping before retry")
                await asyncio.sleep(exc.retry_after)
                try:
                    await self._bot.send_message(chat_id=telegram_id, text=text)
                    success += 1
                except TelegramAPIError as inner_exc:
                    logger.error(f"Broadcast failed for {telegram_id}: {inner_exc}")
                    failure += 1
            except TelegramForbiddenError:
                # User blocked the bot.
                failure += 1
            except TelegramAPIError as exc:
                logger.error(f"Broadcast failed for {telegram_id}: {exc}")
                failure += 1

            # Respect Telegram's ~30 messages/second global limit.
            await asyncio.sleep(0.05)

        await self._logs.finish(log.id, success, failure)
        logger.info(f"Broadcast finished: {success} success, {failure} failed")
        return success, failure
