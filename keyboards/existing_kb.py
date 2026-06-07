from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def kb_existing() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Добавить заявку на ещё одного ребёнка")],
            [KeyboardButton(text="✏️ Редактировать заявку"), KeyboardButton(text="🗑 Удалить заявку")],
            [KeyboardButton(text="↩️ Вернуться в меню")],
        ],
        resize_keyboard=True,
    )
