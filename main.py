"""Entry point for UstaTop Zarafshon Telegram Bot + Mini App web server."""

from __future__ import annotations

import argparse
import asyncio
import logging

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand

from bot.config import Config, load_config
from bot.database import Database
from bot.handlers import register_routers
from webapp.server import create_webapp

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("ustatop")


async def set_bot_commands(bot: Bot) -> None:
    """Register bot slash commands for quick access."""
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Boshlash / Старт"),
            BotCommand(command="report", description="Muammo yozish / Новая заявка"),
            BotCommand(command="parts", description="Ehtiyot qismlar / Запчасти"),
            BotCommand(command="tickets", description="Arizalarim / Мои заявки"),
            BotCommand(command="profile", description="Profil / Профиль"),
            BotCommand(command="contacts", description="Manzil va aloqa / Контакты"),
            BotCommand(command="language", description="Til / Язык (UZ/RU)"),
            BotCommand(command="admin", description="Admin panel"),
            BotCommand(command="broadcast", description="Admin: E'lon yuborish"),
            BotCommand(command="export", description="Admin: CSV Export"),
        ]
    )


async def run_app(config: Config, webapp_only: bool = False) -> None:
    """Initialize DB, start the Mini App HTTP server, and run Telegram polling."""
    db = Database(config.db_path)
    await db.init()
    logger.info("SQLite database ready at %s", config.db_path)

    bot: Bot | None = None
    dp: Dispatcher | None = None

    if not webapp_only:
        if not config.bot_token:
            raise RuntimeError(
                "BOT_TOKEN is missing. Copy .env.example to .env and set BOT_TOKEN."
            )
        bot = Bot(
            token=config.bot_token,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )
        dp = Dispatcher()
        dp.workflow_data.update(db=db, config=config)
        register_routers(dp)
        await set_bot_commands(bot)

    webapp = create_webapp(db=db, config=config, bot=bot)
    runner = web.AppRunner(webapp)
    await runner.setup()
    site = web.TCPSite(runner, host=config.web_host, port=config.web_port)
    await site.start()
    logger.info(
        "Mini App server listening on http://%s:%s (configured WEBAPP_URL=%s)",
        config.web_host,
        config.web_port,
        config.webapp_url or "<not set>",
    )

    try:
        if webapp_only:
            logger.info("Running in --webapp-only mode. Press Ctrl+C to stop.")
            await asyncio.Event().wait()
        else:
            assert dp is not None and bot is not None
            logger.info("Starting Telegram bot polling...")
            await dp.start_polling(bot)
    finally:
        logger.info("Shutting down UstaTop Zarafshon...")
        await runner.cleanup()
        if bot is not None:
            await bot.session.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="UstaTop Zarafshon Bot & Mini App")
    parser.add_argument(
        "--webapp-only",
        action="store_true",
        help="Run only the Mini App web server (useful for UI preview without BOT_TOKEN)",
    )
    args = parser.parse_args()

    config = load_config()
    try:
        asyncio.run(run_app(config=config, webapp_only=args.webapp_only))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
