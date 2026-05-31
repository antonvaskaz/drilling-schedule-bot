from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.services.database import Database

router = Router(name="start")


@router.message(CommandStart())
async def start(message: Message, db: Database) -> None:
    telegram_user = message.from_user
    if telegram_user is None:
        await message.answer("Привет. Не вижу Telegram ID, попробуй ещё раз.")
        return

    linked_user_id = await db.get_linked_user_id(telegram_user.id)
    if linked_user_id:
        await message.answer(
            "Привет. Бот уже привязан к веб-аккаунту.\n\n"
            "Команды:\n"
            "/today — список на сегодня\n"
            "/filter — фильтры"
        )
        return

    await message.answer(
        "Привет. Это бот графика бурения.\n\n"
        "Следующий шаг авторизации: пришли email из веб-аккаунта. "
        "Я отправлю код подтверждения и привяжу Telegram к Supabase."
    )

