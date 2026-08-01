"""APScheduler jobs for periodic maintenance tasks.

The core "7 days per user" logic is evaluated on-demand (at claim time),
so it needs no background job. This scheduler is used for periodic
housekeeping: logging daily stats and pruning old throttle keys.
"""
from __future__ import annotations

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.db.session import get_session
from app.services.config_service import ConfigService
from app.services.user_service import UserService
from app.utils.logger import logger


async def log_daily_stats() -> None:
    """Logs a daily snapshot of users/configs/claims - useful for monitoring."""
    async with get_session() as session:
        user_service = UserService(session)
        config_service = ConfigService(session)
        users_count = await user_service.count_all()
        stats = await config_service.stats()
        logger.info(
            "Daily snapshot | users={} active_configs={} total_configs={} total_claims={}".format(
                users_count, stats["active"], stats["total"], stats["claims"]
            )
        )


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    """Create and configure the APScheduler instance. Caller must call .start()."""
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        log_daily_stats,
        trigger=CronTrigger(hour=0, minute=5),
        id="daily_stats_snapshot",
        replace_existing=True,
    )
    return scheduler
