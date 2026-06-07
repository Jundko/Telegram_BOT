import asyncio

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from keyboards.main_kb import kb_main
from keyboards.existing_kb import kb_existing
from keyboards.form_kb import kb_form_actions
from keyboards.consent_kb import kb_consent
from forma.states import Form
from db import get_applications
from ai_assistant import ask_ai

SUMMER_PROMO = (
    "Летние курсы в «Махаоне» ☀️\n\n"
    "Хотите, чтобы лето прошло не только весело, но и с пользой? "
    "Наши летние программы помогут ребёнку погрузиться в мир IT, развить логику и творческое мышление, "
    "найти новых друзей и определиться с будущей профессией.\n\n"
    "Этим летом у них много интересных программ для школьников:\n\n"
    "☀️ Летний интенсив — 10 дней в центре города (дневное пребывание). "
    "IT, логика, робототехника + экскурсии, игры и новые друзья. "
    "Идеально, чтобы попробовать всё по чуть-чуть.\n\n"
    "⚡️ Короткие курсы: нейросети, 3D-печать, игры, дизайн, монтаж и многое другое.\n\n"
    "Подробнее: mahaon55.ru/summer\n"
    "Телефон: 599-342"
)

router = Router()


def format_all_applications(apps: list) -> str:
    result = f"📋 У вас {len(apps)} заявок(-а):\n\n"
    for i, app in enumerate(apps, start=1):
        d = dict(app)
        result += (
            f"━━━ Заявка №{i} ━━━\n"
            f"👤 Имя: {d.get('name', '—')}\n"
            f"👤 Фамилия: {d.get('lastname', '—')}\n"
            f"👶 Имя ребёнка: {d.get('namechildren', '—')}\n"
            f"👶 Фамилия ребёнка: {d.get('lastnamechildren', '—')}\n"
            f"📞 Телефон: {d.get('phone', '—')}\n"
            f"✉️ Email: {d.get('email', 'Не указан')}\n\n"
        )
    return result


async def _send_summer_promo(message: Message):
    """Отправляет промо-сообщение о летних курсах через 2 секунд (однократно, только на /start)."""
    await asyncio.sleep(2)
    await message.answer(SUMMER_PROMO, reply_markup=kb_main())


@router.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Здравствуйте!👋\nЯ бот Центра обучения «Махаон».\n\nКакой вопрос Вас интересует?",
        parse_mode="HTML",
        reply_markup=kb_main(),
    )
    asyncio.create_task(_send_summer_promo(message))


@router.message(F.text.lower() == "здравствуйте!")
async def start_greeting(message: Message):
    await message.answer(
        "Здравствуйте!👋\nЯ бот Центра обучения Махаон.\n\nКакой вопрос Вас интересует?",
        parse_mode="HTML",
        reply_markup=kb_main(),
    )


@router.message(F.text == "📝 Записаться на пробное занятие")
async def start_form(message: Message, state: FSMContext):
    apps = await get_applications(message.from_user.id)

    if apps:
        await state.set_state(Form.existing)
        text = format_all_applications(apps)
        text += "Что хотите сделать?"
        await message.answer(text, reply_markup=kb_existing())
        return

    await state.update_data(editing_id=None)
    await state.set_state(Form.consent)
    await message.answer(
        "🔒 Перед заполнением заявки предоставьте согласие на обработку персональных данных."
        "\n\n<i>Нажимая кнопку \"✅ Предоставить согласие\", вы соглашаетесь на обработку ваших персональных данных"
        "в соответствии с Федеральным законом от 27.07.2006 №152-ФЗ «О персональных данных», на условиях и для целей, определенных в Согласии на обработку персональных данных *</i>",
        parse_mode="HTML",
        reply_markup=kb_consent(),
    )


@router.message(Form.consent, F.text == "✅ Предоставить согласие")
async def consent_given(message: Message, state: FSMContext):
    await message.answer(
        "✅ Спасибо! Согласие получено.\n\n"
        "📝 Давайте заполним заявку на занятие!\n\n"
        "Вы можете отменить заполнение в любой момент с помощью кнопок ниже.\n\n"
        "Укажите ваше имя:",
        reply_markup=kb_form_actions(),
    )
    await state.set_state(Form.name)


@router.message(Form.consent, F.text == "❌ Отказаться")
async def consent_declined(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❌ Вы отказались предоставлять согласие на обработку данных.\n\n"
        "🏠 Возвращаю Вас в главное меню.",
        reply_markup=kb_main(),
    )


@router.message(Form.consent)
async def consent_unknown(message: Message, state: FSMContext):
    await message.answer(
        "Пожалуйста, воспользуйтесь кнопками ниже для ответа.",
        reply_markup=kb_consent(),
    )


@router.message(Form.waiting_operator)
async def waiting_operator_handler(message: Message, state: FSMContext):
    pass


@router.message(F.text)
async def unknown_message(message: Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state == Form.help_confirm.state:
        await state.clear()

    thinking = await message.answer("⏳ Думаю над ответом...")
    answer = await ask_ai(message.text)
    await thinking.delete()
    answer = answer.replace("**", "").replace("__", "")
    await message.answer(answer, reply_markup=kb_main())