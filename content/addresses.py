from aiogram import Router, F
from aiogram.types import Message
from keyboards.main_kb import kb_main

router = Router()


@router.message(F.text == "📍Адреса")
async def location(message: Message):
    await message.answer(
        "Наши филиалы находятся по адресу:\n"
        "📍Ленина 36, 3 этаж\n"
        "📍Красный путь, 143, 1 этаж (офис 107)\n"
        "📍пр.Мира 33а, 3 этаж, правое крыло\n"
        "📍Конева 12/3, 3 этаж\n"
        "📍Б.Зеленый 9/3, 2 этаж\n"
        '<a href="https://2gis.ru/omsk/branches/70000001066023073?m=73.393009%2C54.962726%2F10.79">Посмотреть на 2GIS</a>',
        parse_mode="HTML",
        reply_markup=kb_main(),
    )
