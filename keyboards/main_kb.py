from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def kb_main() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Образовательная программа"), KeyboardButton(text="👫 О нас")],
            [KeyboardButton(text="📍Адреса"),                     KeyboardButton(text="❗️Помощь")],
            [KeyboardButton(text="📝 Записаться на пробное занятие")],
        ],
        resize_keyboard=True,
    )
