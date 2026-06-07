from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def kb_form_actions() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ Отменить заполнение")],
            [KeyboardButton(text="🔄 Начать заново"), KeyboardButton(text="🏠 Вернуться в меню")],
        ],
        resize_keyboard=True,
    )

def kb_help_actions() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ Отменить заполнение")],
            [KeyboardButton(text="🏠 Вернуться в меню")],
        ],
        resize_keyboard=True,
    )