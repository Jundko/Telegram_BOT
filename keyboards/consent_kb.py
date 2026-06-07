from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def kb_consent() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Предоставить согласие")],
            [KeyboardButton(text="❌ Отказаться")],
        ],
        resize_keyboard=True,
    )
