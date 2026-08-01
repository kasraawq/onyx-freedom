"""Redis-backed throttling middleware to protect the bot against spam."""
from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from redis.asyncio import Redis


class ThrottlingMiddleware(BaseMiddleware):
    """Blocks a user from triggering more than one update per `rate` seconds."""

    def __init__(self, redis: Redis, rate: float = 0.7) -> None:
        self._redis = redis
        self._rate = rate

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        if user is not None:
            key = f"throttle:{user.id}"
            is_set = await self._redis.set(key, "1", nx=True, ex=int(self._rate) or 1)
            if not is_set:
                # Silently drop the update - user is sending too fast.
                return None
        return await handler(event, data)
