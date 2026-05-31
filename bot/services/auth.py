from __future__ import annotations

from aiogram.types import Message

from bot.services.database import Database


async def require_linked_user(message: Message, db: Database) -> str | None:
    telegram_user = message.from_user
    if telegram_user is None:
        await message.answer("Не вижу Telegram ID. Напиши /start.")
        return None
    user_id = await db.get_linked_user_id(telegram_user.id)
    if not user_id:
        await message.answer("Сначала авторизуйся: напиши /start и пришли email из веб-аккаунта.")
        return None
    return user_id

