from aiogram import Router

from bot.handlers import browse, edit, start, voice


def build_router() -> Router:
    router = Router()
    router.include_router(start.router)
    router.include_router(browse.router)
    router.include_router(edit.router)
    router.include_router(voice.router)
    return router

