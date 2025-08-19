from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties

from db.register import register_mongo
from handlers.register import register_handlers

import asyncio
import os


async def main():
    # Getting token and parse mode (Markdown, HTML) from .env
    token = os.getenv("TOKEN")
    parse_mode = os.getenv("PARSE_MODE")

    bot = Bot(token=token, default=DefaultBotProperties(parse_mode=parse_mode))
    dp = Dispatcher()

    register_handlers(dp)

    client = await register_mongo("mongodb://{}:{}@{}:{}".format( 
            os.getenv("MONGO_USERNAME"), 
            os.getenv("MONGO_PASSWORD"),
            os.getenv("MONGO_HOST"),
            os.getenv("MONGO_PORT"),
        )    
    )

    # Skip all updates before bot starts
    await bot.delete_webhook(drop_pending_updates=True)

    # Start polling
    await dp.start_polling(bot, db=client["anonymous-telegram-bot"])

if __name__ == "__main__":
    asyncio.run(main())