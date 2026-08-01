"""Business logic related to user registration and profile management."""
from __future__ import annotations

import datetime as dt

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.user import User
from app.repositories.user_repo import UserRepository
from app.utils.logger import logger
from app.utils.time_utils import remaining_delta


class UserService:
    """Encapsulates use-cases around the User entity."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._users = UserRepository(session)

    async def register(
        self,
        telegram_id: int,
        username: str | None,
        first_name: str | None,
        last_name: str | None,
        language_code: str | None,
        referred_by_code: str | None = None,
    ) -> tuple[User, bool]:
        """Register a new user, or return the existing one. Never duplicates."""
        referred_by_id: int | None = None
        if referred_by_code:
            referrer = await self._users.get_by_referral_code(referred_by_code)
            if referrer and referrer.telegram_id != telegram_id:
                referred_by_id = referrer.telegram_id

        user, created = await self._users.create_if_not_exists(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            language_code=language_code,
            referred_by=referred_by_id,
        )
        if created:
            logger.info(f"New user registered: {telegram_id} (@{username})")
        return user, created

    async def get(self, telegram_id: int) -> User | None:
        return await self._users.get_by_telegram_id(telegram_id)

    async def complete_survey(
        self, telegram_id: int, display_name: str, device: str, client_app: str
    ) -> None:
        await self._users.complete_survey(telegram_id, display_name, device, client_app)
        logger.info(f"User {telegram_id} completed onboarding survey")

    def is_eligible(self, user: User, interval_days: int) -> bool:
        if user.last_claim_at is None:
            return True
        return remaining_delta(user.last_claim_at, interval_days).total_seconds() <= 0

    def time_remaining_text(self, user: User, interval_days: int):
        from app.utils.time_utils import format_remaining_fa

        delta = remaining_delta(user.last_claim_at, interval_days)  # type: ignore[arg-type]
        return format_remaining_fa(delta)

    async def mark_claimed(self, telegram_id: int) -> None:
        await self._users.set_last_claim(telegram_id, dt.datetime.utcnow())

    async def count_all(self) -> int:
        return await self._users.count_all()

    async def list_all_telegram_ids(self) -> list[int]:
        return await self._users.list_all_telegram_ids()

    async def list_all(self) -> list[User]:
        return await self._users.list_all()
