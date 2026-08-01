"""Repository for dynamically-added Admins (in addition to .env admins)."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.admin import Admin


class AdminRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(self) -> list[Admin]:
        result = await self._session.execute(select(Admin))
        return list(result.scalars().all())

    async def add(self, telegram_id: int, label: str | None = None) -> Admin:
        admin = Admin(telegram_id=telegram_id, label=label)
        self._session.add(admin)
        await self._session.flush()
        return admin

    async def exists(self, telegram_id: int) -> bool:
        result = await self._session.execute(
            select(Admin).where(Admin.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none() is not None
