from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from bot.config import get_settings
from bot.handlers import build_router
from bot.services.database import Database
from bot.services.voice import VoiceParser


async def health(_: web.Request) -> web.Response:
    return web.json_response({"ok": True})


async def on_startup(bot: Bot, dispatcher: Dispatcher) -> None:
    settings = dispatcher.workflow_data["settings"]
    if settings.webhook_url:
        await bot.set_webhook(
            settings.webhook_url,
            secret_token=settings.webhook_secret or None,
            drop_pending_updates=True,
        )
        logging.info("Webhook set to %s", settings.webhook_url)


async def on_shutdown(bot: Bot) -> None:
    await bot.session.close()


def build_dispatcher() -> Dispatcher:
    settings = get_settings()
    settings.require_runtime()

    dispatcher = Dispatcher(storage=MemoryStorage())
    dispatcher.include_router(build_router())
    dispatcher.workflow_data.update(
        settings=settings,
        db=Database(settings),
        voice_parser=VoiceParser(
            settings.openai_api_key,
            settings.anthropic_api_key,
            Path(__file__).resolve().parent / "prompts" / "parse_voice.md",
        ),
    )
    dispatcher.startup.register(on_startup)
    dispatcher.shutdown.register(on_shutdown)
    return dispatcher


async def run_webhook(bot: Bot, dispatcher: Dispatcher) -> None:
    settings = dispatcher.workflow_data["settings"]
    app = web.Application()
    app.router.add_get("/health", health)
    SimpleRequestHandler(
        dispatcher=dispatcher,
        bot=bot,
        secret_token=settings.webhook_secret or None,
    ).register(app, path=settings.webhook_path)
    setup_application(app, dispatcher, bot=bot)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", settings.port)
    await site.start()
    logging.info("Webhook server started on port %s", settings.port)
    await asyncio.Event().wait()


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = get_settings()
    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dispatcher = build_dispatcher()

    if settings.webhook_url:
        await run_webhook(bot, dispatcher)
    else:
        logging.info("WEBHOOK_BASE_URL is empty, starting polling for local development")
        await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

