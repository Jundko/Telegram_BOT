from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from forma.states import Form
from forma.validators import is_valid_russian_name, is_valid_phone, is_valid_email, SKIP_WORDS
from keyboards.main_kb import kb_main
from keyboards.form_kb import kb_form_actions
from db import add_application, update_application
from bitrix24 import create_application_lead

router = Router()


def format_application(data: dict) -> str:
    return (
        "📝 Ваша заявка:\n\n"
        f"👤 Имя: {data.get('name', '—')}\n"
        f"👤 Фамилия: {data.get('lastname', '—')}\n"
        f"👶 Имя ребёнка: {data.get('namechildren', '—')}\n"
        f"👶 Фамилия ребёнка: {data.get('lastnamechildren', '—')}\n"
        f"📞 Телефон: {data.get('phone', '—')}\n"
        f"✉️ Email: {data.get('email', 'Не указан')}\n"
    )


@router.message(Form.name, F.text)
async def process_name(message: Message, state: FSMContext):
    from management.cancel import handle_form_service_buttons
    if await handle_form_service_buttons(message, state):
        return
    if not is_valid_russian_name(message.text):
        await message.answer(
            "❌ Пожалуйста, введите корректное имя (только русские буквы).",
            reply_markup=kb_form_actions(),
        )
        return
    await state.update_data(name=message.text.strip())
    await message.answer("Укажите вашу фамилию:", reply_markup=kb_form_actions())
    await state.set_state(Form.lastname)


@router.message(Form.lastname, F.text)
async def process_lastname(message: Message, state: FSMContext):
    from management.cancel import handle_form_service_buttons
    if await handle_form_service_buttons(message, state):
        return
    if not is_valid_russian_name(message.text):
        await message.answer(
            "❌ Пожалуйста, введите корректную фамилию (только русские буквы).",
            reply_markup=kb_form_actions(),
        )
        return
    await state.update_data(lastname=message.text.strip())
    await message.answer("Укажите имя ребёнка:", reply_markup=kb_form_actions())
    await state.set_state(Form.namechildren)


@router.message(Form.namechildren, F.text)
async def process_namechildren(message: Message, state: FSMContext):
    from management.cancel import handle_form_service_buttons
    if await handle_form_service_buttons(message, state):
        return
    if not is_valid_russian_name(message.text):
        await message.answer(
            "❌ Пожалуйста, введите корректное имя ребёнка (только русские буквы).",
            reply_markup=kb_form_actions(),
        )
        return
    await state.update_data(namechildren=message.text.strip())
    await message.answer("Укажите фамилию ребёнка:", reply_markup=kb_form_actions())
    await state.set_state(Form.lastnamechildren)


@router.message(Form.lastnamechildren, F.text)
async def process_lastnamechildren(message: Message, state: FSMContext):
    from management.cancel import handle_form_service_buttons
    if await handle_form_service_buttons(message, state):
        return
    if not is_valid_russian_name(message.text):
        await message.answer(
            "❌ Пожалуйста, введите корректную фамилию ребёнка (только русские буквы).",
            reply_markup=kb_form_actions(),
        )
        return
    await state.update_data(lastnamechildren=message.text.strip())
    await message.answer(
        "Укажите ваш номер телефона (только цифры):\nПример: 9123456789",
        reply_markup=kb_form_actions(),
    )
    await state.set_state(Form.phone)


@router.message(Form.phone, F.text)
async def process_phone(message: Message, state: FSMContext):
    from management.cancel import handle_form_service_buttons
    if await handle_form_service_buttons(message, state):
        return
    ok, err = is_valid_phone(message.text)
    if not ok:
        await message.answer(err, reply_markup=kb_form_actions())
        return
    await state.update_data(phone=message.text.strip())
    await message.answer(
        "Укажите ваш email (или напишите «пропустить»):",
        reply_markup=kb_form_actions(),
    )
    await state.set_state(Form.email)


@router.message(Form.email, F.text)
async def process_email(message: Message, state: FSMContext):
    from management.cancel import handle_form_service_buttons
    if await handle_form_service_buttons(message, state):
        return

    email = message.text.strip()

    if email.lower() in SKIP_WORDS:
        email = "Не указан"
    else:
        ok, err = is_valid_email(email)
        if not ok:
            await message.answer(err, reply_markup=kb_form_actions())
            return

    await state.update_data(email=email)
    data = await state.get_data()
    editing_id = data.get("editing_id")

    if editing_id:
        await update_application(editing_id, data)
        text = "✅ Заявка обновлена!\n\n" + format_application(data)
    else:
        await add_application(message.from_user.id, data)
        text = "✅ Спасибо! Ваша заявка принята!\n\n" + format_application(data)

    text += "\nСкоро с вами свяжется наш сотрудник для уточнения деталей!"
    await message.answer(text, reply_markup=kb_main())
    await state.clear()

    user = message.from_user
    lead_id = await create_application_lead(
        telegram_id=user.id,
        username=user.username,
        data=data,
    )
    if lead_id:
        await message.answer(
            f"📋 Ваша заявка зарегистрирована в нашей системе под номером #{lead_id}.",
            reply_markup=kb_main(),
        )