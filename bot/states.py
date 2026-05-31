from aiogram.fsm.state import State, StatesGroup


class EditClient(StatesGroup):
    waiting_for_second_column = State()


class VoicePreview(StatesGroup):
    waiting_for_confirmation = State()

