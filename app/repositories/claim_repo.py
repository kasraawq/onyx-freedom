"""Repository for Claim persistence operations."""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.claim import Claim


class ClaimRepository:
    """Encapsulates all database access for claim history."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self, user_telegram_id: int, config_id: int, is_bonus: bool = False
    ) -> Claim:
        claim = Claim(
            user_telegram_id=user_telegram_id,
            config_id=config_id,
            is_bonus=is_bonus,
        )
        self._session.add(claim)
        await self._session.flush()
        return claim

    async def count_all(self) -> int:
        result = await self._session.execute(select(func.count(Claim.id)))
        return int(result.scalar_one())

    async def count_for_user(self, user_telegram_id: int) -> int:
        result = await self._session.execute(
            select(func.count(Claim.id)).where(Claim.user_telegram_id == user_telegram_id)
        )
        return int(result.scalar_one())
