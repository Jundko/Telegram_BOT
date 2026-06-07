from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from datetime import datetime, timezone, timedelta
from keyboards.main_kb import kb_main
from keyboards.form_kb import kb_help_actions
from forma.states import Form
from forma.validators import is_valid_phone, SKIP_WORDS
from db import get_operator_call, set_operator_call
from bitrix24 import create_help_lead

router = Router()

COOLDOWN_MINUTES = 5


@router.message(F.text == "❗️Помощь")
async def help_handler(message: Message, state: FSMContext):
    await state.set_state(Form.help_confirm)
    await message.answer(
        "Вы хотите позвать сотрудника?\nНапишите «Да» или «Нет».",
        reply_markup=kb_main(),
    )


@router.message(Form.help_confirm, F.text)
async def help_confirm_handler(message: Message, state: FSMContext):
    text = message.text.strip().lower()

    if text == "да":
        last_call = await get_operator_call(message.from_user.id)

        if last_call:
            called_at = datetime.fromisoformat(last_call["called_at"]).replace(tzinfo=timezone.utc)
            now = datetime.now(timezone.utc)
            diff = now - called_at

            if diff < timedelta(minutes=COOLDOWN_MINUTES):
                remaining = COOLDOWN_MINUTES - int(diff.total_seconds() // 60)
                await state.clear()
                await message.answer(
                    f"Ваше обращение уже зарегистрировано.\n\n"
                    f"Повторный вызов будет доступен через {remaining} мин.",
                    reply_markup=kb_main(),
                )
                return

        await state.set_state(Form.help_phone)
        await message.answer(
            "Предоставьте Ваш номер телефона, чтобы сотрудник мог связаться с Вами.\n\n"
            "Напишите «пропустить», чтобы не указывать номер телефона.",
            reply_markup=kb_help_actions(),
        )

    elif text == "нет":
        await state.clear()
        await message.answer(
            "Хорошо, если понадобится помощь сотрудника, нажмите ещё раз на кнопку «❗️Помощь».",
            reply_markup=kb_main(),
        )

    else:
        await state.clear()


@router.message(Form.help_phone, F.text)
async def help_phone_handler(message: Message, state: FSMContext):
    from management.cancel import handle_form_service_buttons
    if await handle_form_service_buttons(message, state):
        return

    phone_text = message.text.strip()

    if phone_text.lower() in SKIP_WORDS:
        phone = None
    else:
        ok, err = is_valid_phone(phone_text)
        if not ok:
            await message.answer(err, reply_markup=kb_help_actions())
            return
        phone = phone_text

    await set_operator_call(message.from_user.id)
    await state.clear()

    phone_display = f"+7{phone}" if phone else "не указан"

    await message.answer(
        "✅ Ваше обращение передано сотруднику.\n\n"
        "Сотрудник свяжется с Вами через официальный аккаунт "
        "«ЦО Махаон» или позвонит на номер, который Вы предоставили.",
        reply_markup=kb_main(),
    )

    user = message.from_user
    full_name = " ".join(filter(None, [user.first_name, user.last_name]))
    await create_help_lead(
        telegram_id=user.id,
        username=user.username,
        full_name=full_name or None,
        phone=phone_display,
    )