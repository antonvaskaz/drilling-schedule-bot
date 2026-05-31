from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.keyboards.rows import confirm_delete
from bot.services.database import Database
from bot.states import EditClient

router = Router(name="edit")


@router.callback_query(F.data.startswith("edit:"))
async def start_edit(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    client_id = callback.data.split(":", 1)[1]
    row = await db.fetch_client(client_id)
    if not row:
        await callback.answer("Строка не найдена", show_alert=True)
        return
    await state.set_state(EditClient.waiting_for_second_column)
    await state.update_data(client_id=client_id)
    await callback.message.answer("Введи новое значение 2-й колонки.")
    await callback.answer()


@router.message(EditClient.waiting_for_second_column)
async def save_second_column(message: Message, state: FSMContext, db: Database) -> None:
    if not message.text:
        await message.answer("Нужен текст для 2-й колонки.")
        return
    data = await state.get_data()
    client_id = data["client_id"]
    telegram_user = message.from_user
    user_id = await db.get_linked_user_id(telegram_user.id) if telegram_user else None
    if not user_id:
        await message.answer("Сначала авторизуйся через /start.")
        await state.clear()
        return
    await db.update_second_column(client_id, message.text, user_id)
    await state.clear()
    await message.answer("Сохранено.")


@router.callback_query(F.data.startswith("delete:"))
async def ask_delete(callback: CallbackQuery) -> None:
    client_id = callback.data.split(":", 1)[1]
    await callback.message.answer("Удалить строку?", reply_markup=confirm_delete(client_id))
    await callback.answer()


@router.callback_query(F.data.startswith("delete_cancel:"))
async def cancel_delete(callback: CallbackQuery) -> None:
    await callback.message.answer("Удаление отменено.")
    await callback.answer()


@router.callback_query(F.data.startswith("delete_confirm:"))
async def confirm_delete_callback(callback: CallbackQuery, db: Database) -> None:
    client_id = callback.data.split(":", 1)[1]
    telegram_user = callback.from_user
    user_id = await db.get_linked_user_id(telegram_user.id)
    if not user_id:
        await callback.message.answer("Сначала авторизуйся через /start.")
        await callback.answer()
        return
    await db.soft_delete(client_id, user_id)
    await callback.message.answer("Удалено. Это soft-delete, запись осталась в истории.")
    await callback.answer()

