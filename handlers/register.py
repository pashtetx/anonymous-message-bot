from aiogram import Dispatcher, Bot, Router
from .user import register_user_handlers

def register_handlers(dp: Dispatcher):
    router = Router(name="user")
    register_user_handlers(router)

    dp.include_router(router)