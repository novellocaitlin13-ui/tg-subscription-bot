import asyncio
import logging

from aiogram import Bot, Dispatcher

from . import db
from .config import config
from .handlers import router
from .scheduler import start_scheduler


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    if not config.token:
        raise SystemExit("BOT_TOKEN is not set — copy .env.example to .env")

    await db.init()

    bot = Bot(config.token)
    dp = Dispatcher()
    dp.include_router(router)

    start_scheduler(bot)

    logging.info("Bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
