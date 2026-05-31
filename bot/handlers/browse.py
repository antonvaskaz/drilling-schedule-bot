from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from bot.keyboards.rows import row_actions
from bot.services.auth import require_linked_user
from bot.services.database import Database
from bot.services.formatting import format_client, group_by_status

router = Router(name="browse")


@router.message(Command("today"))
async def today(message: Message, db: Database) -> None:
    user_id = await require_linked_user(message, db)
    if not user_id:
        return

    day = datetime.now(ZoneInfo("Europe/Moscow")).date()
    rows = await db.fetch_today(day)
    if not rows:
        await message.answer(f"На сегодня ({day.strftime('%d.%m.%Y')}) строк нет.")
        return

    await message.answer(f"Сегодня ({day.strftime('%d.%m.%Y')}): {len(rows)} строк")
    for status, status_rows in group_by_status(rows):
        await message.answer(f"<b>{status}</b>")
        for row in status_rows:
            await message.answer(
                format_client(row),
                reply_markup=row_actions(row["id"], row.get("phone_plain")),
            )


@router.message(Command("filter"))
async def filter_command(message: Message, db: Database) -> None:
    user_id = await require_linked_user(message, db)
    if not user_id:
        return
    await message.answer("Фильтры будут в следующей фазе: Статус, Дата, Буровик, Источник.")

