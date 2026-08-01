"""Business logic related to config storage and distribution."""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.config import ConfigEntry
from app.repositories.claim_repo import ClaimRepository
from app.repositories.config_repo import ConfigRepository
from app.utils.logger import logger
from app.utils.validators import is_valid_config


@dataclass
class ClaimResult:
    success: bool
    config: ConfigEntry | None = None
    reason: str | None = None


class ConfigService:
    """Encapsulates use-cases around config entries and claims."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._configs = ConfigRepository(session)
        self._claims = ClaimRepository(session)

    async def add_config(self, raw_text: str) -> ConfigEntry | None:
        if not is_valid_config(raw_text):
            return None
        entry = await self._configs.add(raw_text)
        logger.info(f"Admin added new config id={entry.id}")
        return entry

    async def deliver_config(
        self, telegram_id: int, is_bonus: bool = False
    ) -> ClaimResult:
        entry = await self._configs.get_one_active()
        if entry is None:
            return ClaimResult(success=False, reason="no_active_config")

        await self._configs.mark_used(entry.id)
        await self._claims.create(telegram_id, entry.id, is_bonus=is_bonus)
        logger.info(
            f"Delivered config id={entry.id} to user={telegram_id} bonus={is_bonus}"
        )
        return ClaimResult(success=True, config=entry)

    async def set_active(self, config_id: int, active: bool) -> bool:
        return await self._configs.set_active(config_id, active)

    async def delete_config(self, config_id: int) -> bool:
        return await self._configs.delete(config_id)

    async def list_configs(self, limit: int = 50, offset: int = 0) -> list[ConfigEntry]:
        return await self._configs.list_all(limit=limit, offset=offset)

    async def stats(self) -> dict[str, int]:
        return {
            "active": await self._configs.count_active(),
            "total": await self._configs.count_all(),
            "claims": await self._claims.count_all(),
        }
