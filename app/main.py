"""Onyx Freedom - main application entrypoint.

Wires together the Bot, Dispatcher, routers, middlewares, storage and
scheduler, then runs the bot in either long-polling or webhook mode.
"""
from __future__ import annotations

import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web
from redis.asyncio import Redis

from app.bot.handlers import admin, questionnaire, user
from app.bot.middlewares.db import DbSessionMiddleware
from app.bot.middlewares.throttling import ThrottlingMiddleware
from app.config import get_settings
from app.scheduler.jobs import setup_scheduler
from app.utils.logger import logger

settings = get_settings()


def create_dispatcher(redis: Redis) -> Dispatcher:
    """Build the Dispatcher with storage, middlewares and routers registered."""
    storage = RedisStorage(redis=redis)
    dispatcher = Dispatcher(storage=storage)

    # Middlewares (order matters - db session must be available to all handlers)
    dispatcher.update.middleware(DbSessionMiddleware())
    dispatcher.message.middleware(ThrottlingMiddleware(redis=redis, rate=0.6))
    dispatcher.callback_query.middleware(ThrottlingMiddleware(redis=redis, rate=0.4))

    # Routers - admin first so admin-only filters take precedence where relevant
    dispatcher.include_router(admin.router)
    dispatcher.include_router(questionnaire.router)
    dispatcher.include_router(user.router)

    return dispatcher


async def _on_startup_polling(bot: Bot) -> None:
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("Onyx Freedom started in POLLING mode")


async def run_polling() -> None:
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = create_dispatcher(redis)

    scheduler = setup_scheduler(bot)
    scheduler.start()

    try:
        await _on_startup_polling(bot)
        await dispatcher.start_polling(bot, allowed_updates=dispatcher.resolve_used_update_types())
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()
        await redis.aclose()


async def run_webhook() -> None:
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = create_dispatcher(redis)

    scheduler = setup_scheduler(bot)
    scheduler.start()

    if settings.webhook_host:
        await bot.set_webhook(
            url=settings.webhook_url,
            secret_token=settings.webhook_secret,
            drop_pending_updates=True,
        )
        logger.info(f"Onyx Freedom started in WEBHOOK mode at {settings.webhook_url}")
    else:
        logger.warning(
            "WEBHOOK_HOST is empty - server will start but Telegram webhook was NOT "
            "registered yet. Set WEBHOOK_HOST and redeploy once you know the public URL "
            "(e.g. the Cloud Run service URL)."
        )

    app = web.Application()

    async def health(_request: web.Request) -> web.Response:
        return web.Response(text="Onyx Freedom is running.")

    app.router.add_get("/", health)

    SimpleRequestHandler(
        dispatcher=dispatcher,
        bot=bot,
        secret_token=settings.webhook_secret,
    ).register(app, path=settings.webhook_path)
    setup_application(app, dispatcher, bot=bot)

    runner = web.AppRunner(app)
    await runner.setup()
    # Cloud Run requires binding to 0.0.0.0:$PORT.
    site = web.TCPSite(runner, "0.0.0.0", settings.effective_port)
    await site.start()
    logger.info(f"HTTP server listening on 0.0.0.0:{settings.effective_port}")

    try:
        # Keep the process alive.
        await asyncio.Event().wait()
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()
        await redis.aclose()
        await runner.cleanup()


def main() -> None:
    if settings.run_mode == "webhook":
        asyncio.run(run_webhook())
    else:
        asyncio.run(run_polling())


if __name__ == "__main__":
    main()
