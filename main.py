import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.session.aiohttp import AiohttpSession

from content import about, education, addresses, help
from forma import handlers as forma_handlers
from management import existing, menu
from db import init_db, close_pool

import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")


async def main():
    logging.basicConfig(level=logging.INFO)

    await init_db()

    import ssl
    from aiohttp_socks import ProxyConnector

    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    connector = ProxyConnector.from_url(
        "http://127.0.0.1:10809",
        ssl=ssl_context
    )
    session = AiohttpSession()
    session._connector = connector
    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher(storage=MemoryStorage())

    dp.include_router(about.router)
    dp.include_router(education.router)
    dp.include_router(addresses.router)
    dp.include_router(help.router)
    dp.include_router(existing.router)
    dp.include_router(forma_handlers.router)
    dp.include_router(menu.router)

    try:
        await dp.start_polling(bot)
    finally:
        await close_pool()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())