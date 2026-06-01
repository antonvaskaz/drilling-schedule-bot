from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def row_actions(client_id: str, phone: str | None = None) -> InlineKeyboardMarkup:
    buttons: list[list[InlineKeyboardButton]] = []
    first_row: list[InlineKeyboardButton] = []
    if phone:
        first_row.append(InlineKeyboardButton(text="Позвонить", url=f"tel:{phone}"))
    first_row.extend(
        [
            InlineKeyboardButton(text="Изменить", callback_data=f"edit:{client_id}"),
            InlineKeyboardButton(text="Удалить", callback_data=f"delete:{client_id}"),
        ]
    )
    buttons.append(first_row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_delete(client_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Да, удалить",
                    callback_data=f"delete_confirm:{client_id}",
                ),
                InlineKeyboardButton(text="Отмена", callback_data=f"delete_cancel:{client_id}"),
            ]
        ]
    )
