from aiogram import Router
from aiogram.types import Message

router = Router(name="voice")


@router.message(lambda message: message.voice is not None)
async def voice_message(message: Message) -> None:
    await message.answer(
        "Голосовой ввод будет включен в Фазе 4. "
        "Запись в базу будет только после preview и подтверждения."
    )

