"""Business logic for the referral / invite bonus system."""
from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.repositories.user_repo import UserRepository
from app.utils.logger import logger

settings = get_settings()


class ReferralService:
    """Tracks referral counts and grants bonus configs every N referrals."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._users = UserRepository(session)

    def build_referral_link(self, telegram_id: int) -> str:
        return f"https://t.me/{settings.bot_username}?start={telegram_id}"

    async def register_referral_and_check_bonus(self, referrer_telegram_id: int) -> bool:
        """Increment referrer's count; return True if a bonus config is now owed."""
        new_count = await self._users.increment_referral_count(referrer_telegram_id)
        if new_count > 0 and new_count % settings.referrals_for_bonus == 0:
            logger.info(
                f"User {referrer_telegram_id} reached {new_count} referrals - bonus owed"
            )
            return True
        return False

    async def mark_bonus_granted(self, telegram_id: int) -> None:
        await self._users.increment_bonus_granted(telegram_id)
