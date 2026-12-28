from aiogram import Bot
from handlers.tickets import dp
from handlers.tickets import *
from services.db import *
import asyncio
import os


async def main():
    if not await create_table():
        return
    bot = Bot(token=os.getenv("BOT_TOKEN"))
    print("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())