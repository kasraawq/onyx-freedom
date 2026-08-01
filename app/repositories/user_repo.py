"""Repository for User persistence operations."""
from __future__ import annotations

import datetime as dt
import secrets
import string

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.user import User


def _generate_referral_code(length: int = 8) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


class UserRepository:
    """Encapsulates all database access for the User entity."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_telegram_id(self, telegram_id: int) -> User | None:
        result = await self._session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()

    async def get_by_referral_code(self, code: str) -> User | None:
        result = await self._session.execute(
            select(User).where(User.referral_code == code)
        )
        return result.scalar_one_or_none()

    async def create_if_not_exists(
        self,
        telegram_id: int,
        username: str | None,
        first_name: str | None,
        last_name: str | None,
        language_code: str | None,
        referred_by: int | None = None,
    ) -> tuple[User, bool]:
        """Return (user, created). Never duplicates an existing user."""
        existing = await self.get_by_telegram_id(telegram_id)
        if existing:
            return existing, False

        code = _generate_referral_code()
        while await self.get_by_referral_code(code):
            code = _generate_referral_code()

        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            language_code=language_code,
            referral_code=code,
            referred_by=referred_by,
        )
        self._session.add(user)
        await self._session.flush()
        return user, True

    async def complete_survey(
        self, telegram_id: int, display_name: str, device: str, client_app: str
    ) -> None:
        user = await self.get_by_telegram_id(telegram_id)
        if user is None:
            return
        user.display_name = display_name
        user.device = device
        user.client_app = client_app
        user.survey_completed = True
        await self._session.flush()

    async def set_last_claim(self, telegram_id: int, when: dt.datetime) -> None:
        user = await self.get_by_telegram_id(telegram_id)
        if user is None:
            return
        user.last_claim_at = when
        user.total_claims += 1
        await self._session.flush()

    async def increment_referral_count(self, telegram_id: int) -> int:
        user = await self.get_by_telegram_id(telegram_id)
        if user is None:
            return 0
        user.referral_count += 1
        await self._session.flush()
        return user.referral_count

    async def increment_bonus_granted(self, telegram_id: int) -> None:
        user = await self.get_by_telegram_id(telegram_id)
        if user is None:
            return
        user.bonus_configs_granted += 1
        await self._session.flush()

    async def count_all(self) -> int:
        result = await self._session.execute(select(func.count(User.id)))
        return int(result.scalar_one())

    async def list_all_telegram_ids(self) -> list[int]:
        result = await self._session.execute(select(User.telegram_id))
        return [row[0] for row in result.all()]

    async def list_all(self) -> list[User]:
        result = await self._session.execute(select(User).order_by(User.id))
        return list(result.scalars().all())

    async def set_blocked(self, telegram_id: int, blocked: bool) -> None:
        user = await self.get_by_telegram_id(telegram_id)
        if user is None:
            return
        user.is_blocked = blocked
        await self._session.flush()
