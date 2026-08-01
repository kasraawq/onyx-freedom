"""Repository for ConfigEntry persistence operations."""
from __future__ import annotations

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.config import ConfigEntry


class ConfigRepository:
    """Encapsulates all database access for V2Ray config entries."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, config_text: str) -> ConfigEntry:
        entry = ConfigEntry(config=config_text.strip(), active=True, used=0)
        self._session.add(entry)
        await self._session.flush()
        return entry

    async def get_by_id(self, config_id: int) -> ConfigEntry | None:
        result = await self._session.execute(
            select(ConfigEntry).where(ConfigEntry.id == config_id)
        )
        return result.scalar_one_or_none()

    async def get_one_active(self) -> ConfigEntry | None:
        """Pick the least-used active config (load balancing across configs)."""
        result = await self._session.execute(
            select(ConfigEntry)
            .where(ConfigEntry.active.is_(True))
            .order_by(ConfigEntry.used.asc(), ConfigEntry.created_at.asc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def mark_used(self, config_id: int) -> None:
        await self._session.execute(
            update(ConfigEntry)
            .where(ConfigEntry.id == config_id)
            .values(used=ConfigEntry.used + 1)
        )
        await self._session.flush()

    async def set_active(self, config_id: int, active: bool) -> bool:
        entry = await self.get_by_id(config_id)
        if entry is None:
            return False
        entry.active = active
        await self._session.flush()
        return True

    async def delete(self, config_id: int) -> bool:
        entry = await self.get_by_id(config_id)
        if entry is None:
            return False
        await self._session.delete(entry)
        await self._session.flush()
        return True

    async def list_all(self, limit: int = 50, offset: int = 0) -> list[ConfigEntry]:
        result = await self._session.execute(
            select(ConfigEntry)
            .order_by(ConfigEntry.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def count_active(self) -> int:
        result = await self._session.execute(
            select(func.count(ConfigEntry.id)).where(ConfigEntry.active.is_(True))
        )
        return int(result.scalar_one())

    async def count_all(self) -> int:
        result = await self._session.execute(select(func.count(ConfigEntry.id)))
        return int(result.scalar_one())
