from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from forma.states import Form
from keyboards.main_kb import kb_main
from keyboards.existing_kb import kb_existing
from keyboards.form_kb import kb_form_actions
from db import get_applications, get_application_by_id, delete_application_by_id, delete_all_applications

router = Router()


def format_application(data, index: int = None) -> str:
    prefix = f"📋 Заявка №{index}:\n\n" if index else "📋 Ваша заявка:\n\n"
    d = dict(data)
    return (
        prefix +
        f"👤 Имя: {d.get('name', '—')}\n"
        f"👤 Фамилия: {d.get('lastname', '—')}\n"
        f"👶 Имя ребёнка: {d.get('namechildren', '—')}\n"
        f"👶 Фамилия ребёнка: {d.get('lastnamechildren', '—')}\n"
        f"📞 Телефон: {d.get('phone', '—')}\n"
        f"✉️ Email: {d.get('email', 'Не указан')}\n"
    )


def format_all_applications(apps: list) -> str:
    result = f"У вас {len(apps)} заявок(-а):\n\n"
    for i, app in enumerate(apps, start=1):
        result += format_application(app, index=i)
        result += "\n"
    return result


@router.message(Form.existing, F.text == "➕ Добавить заявку на ещё одного ребёнка")
async def add_another(message: Message, state: FSMContext):
    await state.update_data(editing_id=None)
    await message.answer(
        "📝 Заполним новую заявку!\n\nУкажите ваше имя:",
        reply_markup=kb_form_actions(),
    )
    await state.set_state(Form.name)


@router.message(Form.existing, F.text == "✏️ Редактировать заявку")
async def ask_edit(message: Message, state: FSMContext):
    apps = await get_applications(message.from_user.id)
    if len(apps) == 1:
        await state.update_data(editing_id=apps[0]["id"])
        await message.answer(
            "✏️ Редактируем заявку. Укажите ваше имя:",
            reply_markup=kb_form_actions(),
        )
        await state.set_state(Form.name)
    else:
        text = format_all_applications(apps)
        text += "Введите номер заявки, которую хотите отредактировать:"
        await message.answer(text, reply_markup=kb_form_actions())
        await state.update_data(apps_ids=[a["id"] for a in apps])
        await state.set_state(Form.choose_edit)


@router.message(Form.choose_edit, F.text)
async def process_choose_edit(message: Message, state: FSMContext):
    from management.cancel import handle_form_service_buttons
    if await handle_form_service_buttons(message, state):
        return

    data = await state.get_data()
    apps_ids = data.get("apps_ids", [])

    if not message.text.isdigit() or int(message.text) < 1 or int(message.text) > len(apps_ids):
        await message.answer(
            f"❌ Введите число от 1 до {len(apps_ids)}:",
            reply_markup=kb_form_actions(),
        )
        return

    chosen_id = apps_ids[int(message.text) - 1]
    await state.update_data(editing_id=chosen_id)
    await message.answer(
        f"✏️ Редактируем заявку №{message.text}. Укажите ваше имя:",
        reply_markup=kb_form_actions(),
    )
    await state.set_state(Form.name)


@router.message(Form.existing, F.text == "🗑 Удалить заявку")
async def ask_delete(message: Message, state: FSMContext):
    apps = await get_applications(message.from_user.id)
    if len(apps) == 1:
        await delete_application_by_id(apps[0]["id"])
        await state.clear()
        await message.answer(
            "🗑 Заявка удалена.",
            reply_markup=kb_main(),
        )
    else:
        text = format_all_applications(apps)
        text += (
            f"Введите номер заявки для удаления (1–{len(apps)}),\n"
            f"или напишите «все» чтобы удалить все заявки:"
        )
        await message.answer(text, reply_markup=kb_form_actions())
        await state.update_data(apps_ids=[a["id"] for a in apps])
        await state.set_state(Form.choose_delete)


@router.message(Form.choose_delete, F.text)
async def process_choose_delete(message: Message, state: FSMContext):
    from management.cancel import handle_form_service_buttons
    if await handle_form_service_buttons(message, state):
        return

    data = await state.get_data()
    apps_ids = data.get("apps_ids", [])
    text = message.text.strip().lower()

    if text == "все":
        await delete_all_applications(message.from_user.id)
        await state.clear()
        await message.answer("🗑 Все заявки удалены.", reply_markup=kb_main())
        return

    if not message.text.isdigit() or int(message.text) < 1 or int(message.text) > len(apps_ids):
        await message.answer(
            f"❌ Введите число от 1 до {len(apps_ids)} или «все»:",
            reply_markup=kb_form_actions(),
        )
        return

    chosen_id = apps_ids[int(message.text) - 1]
    await delete_application_by_id(chosen_id)
    await state.clear()
    await message.answer(
        f"🗑 Заявка №{message.text} удалена.",
        reply_markup=kb_main(),
    )


@router.message(Form.existing, F.text == "↩️ Вернуться в меню")
async def existing_back_to_menu(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🏠 Возвращаю вас в главное меню.", reply_markup=kb_main())
