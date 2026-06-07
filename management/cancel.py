from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from keyboards.main_kb import kb_main
from keyboards.form_kb import kb_form_actions
from forma.states import Form

CANCEL_TEXTS = {"❌ Отменить заполнение", "🔄 Начать заново", "🏠 Вернуться в меню"}


async def handle_form_service_buttons(message: Message, state: FSMContext) -> bool:
    text = message.text.strip()

    if text == "❌ Отменить заполнение":
        await state.clear()
        await message.answer(
            "❌ Заполнение отменено. Ваши данные не сохранены.\n\nВозвращаю вас в главное меню.",
            reply_markup=kb_main(),
        )
        return True

    if text == "🔄 Начать заново":
        await state.clear()
        await message.answer(
            "🔄 Начнём заново!\n\nУкажите ваше имя:",
            reply_markup=kb_form_actions(),
        )
        await state.set_state(Form.name)
        return True

    if text == "🏠 Вернуться в меню":
        await state.clear()
        await message.answer(
            "🏠 Возвращаю вас в главное меню.",
            reply_markup=kb_main(),
        )
        return True

    return False
