"""Repository for editable BotSetting key-value pairs."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.settings import BotSetting


class SettingsRepository:
    """Encapsulates all database access for runtime-editable settings."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, key: str, default: str | None = None) -> str | None:
        result = await self._session.execute(
            select(BotSetting).where(BotSetting.key == key)
        )
        row = result.scalar_one_or_none()
        return row.value if row else default

    async def set(self, key: str, value: str) -> None:
        result = await self._session.execute(
            select(BotSetting).where(BotSetting.key == key)
        )
        row = result.scalar_one_or_none()
        if row:
            row.value = value
        else:
            self._session.add(BotSetting(key=key, value=value))
        await self._session.flush()

    async def get_all(self) -> dict[str, str]:
        result = await self._session.execute(select(BotSetting))
        return {row.key: row.value for row in result.scalars().all()}
