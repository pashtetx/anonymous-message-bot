from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramForbiddenError
from aiogram import Bot, Router, F

from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from aiogram.utils.deep_linking import create_start_link
from db.entities.user import UserEntity
from db.entities.message import MessageEntity

from pymongo.database import Database
from aiogram.filters.command import CommandStart, Command, CommandObject

from kbs.menus import clear_menu
from filters.callback_data import ClearCallbackData

from utils import escape

import os

class HandleMessageToSend(StatesGroup):
    message = State()

async def start_deep_link(message: Message, db: Database, command: CommandObject, state: FSMContext) -> None:
    if await state.get_value("blocked"): return await message.answer("😠 Погоди, успокойся\\.\\.\\.")
    model = UserEntity(
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
        telegram_id=message.from_user.id,
    )
    user = await model.create_or_get(db.users, {"telegram_id":message.from_user.id})
    if user.username != model.username or user.first_name != model.first_name or \
        user.last_name != model.last_name:
        await model.update(db.users, {"telegram_id":message.from_user.id})
    await message.answer(
        "❤️ Отправьте сообщение, которое вы хотите отправить получателю\\.",
        reply_markup=clear_menu()
    )
    try:
        receiver_id = int(command.args)
        if receiver_id == message.from_user.id and not bool(os.getenv("ALLOW_SELF_CHATTING")):
            return await message.answer("😢 Нельзя отправлять сообщения самому себе\\.")
        await state.set_data({"receiver_id":receiver_id})
        await state.set_state(HandleMessageToSend.message)
    except ValueError:
        await message.answer("😰 Произошла ошибка, неверная ссылка\\.")

async def start(message: Message, db: Database, bot: Bot) -> None:
    await UserEntity(
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
        telegram_id=message.from_user.id,
    ).create_or_get(db.users, {"telegram_id":message.from_user.id})
    link = (await create_start_link(bot, payload=message.from_user.id,))
    response = (
        f"👋 Привет\\! Я принимаю *анонимные сообщения* от других людей и отправляюю их тебе\\.\n\n"
        "Чтобы получить сообщения поставь эту ссылку себе в *тг/инста/тт профиль*\n"
        f"👉  [{escape(link[8:])}]({link})\n\n"
        f"🎲 _Кстати, ты еще можешь написать /random и отправишь сообщение случайному пользователю этога бота_"
    )
    await message.answer(response)

async def random(message: Message, db: Database, state: FSMContext) -> None:
    if await state.get_value("blocked"): return await message.answer("😠 Погоди, успокойся\\.\\.\\.")
    receiver_id =  await UserEntity.random(db.users, {"telegram_id":{"$ne":message.from_user.id}})
    if not receiver_id:
        return await message.answer("😭 Я знаю только тебя, и не знаю кому могу отправить сообщение\\(")
    await message.answer(
        "❤️ Отправьте сообщение, которое вы хотите отправить получателю\\.",
        reply_markup=clear_menu()
    )
    await state.set_data({"receiver_id":receiver_id})
    await state.set_state(HandleMessageToSend.message)

async def handle_message_to_send(message: Message, db: Database, bot: Bot, state: FSMContext) -> None:
    receiver_id = await state.get_value("receiver_id")
    sender_id = message.from_user.id
    await state.clear()
    enitity = MessageEntity(sender_id=sender_id, receiver_id=receiver_id)
    enitity.from_message(message)
    try:
        await enitity.send(bot, state, db)
        await enitity.save(db.messages)
    except TelegramForbiddenError:
        await UserEntity.delete(db.users, {"telegram_id":receiver_id})

async def answer(message: Message, db: Database, bot: Bot, state: FSMContext) -> None:
    if await state.get_value("blocked"): return await message.answer("😠 Погоди, успокойся\\.\\.\\.")
    reply_message_id = message.reply_to_message.message_id
    receiver_id = message.from_user.id
    entity = await MessageEntity.get_by_params(
        db.messages, 
        {"receiver_id":receiver_id, "message_reply_id":reply_message_id}
    )
    try:
        if entity:
            enitity = MessageEntity(sender_id=receiver_id, receiver_id=entity.sender_id)
            enitity.from_message(message)
            await enitity.send(bot, state, db)
            await enitity.save(db.messages)
    except TelegramForbiddenError:
        await UserEntity.delete(db.users, {"telegram_id":receiver_id})

async def clear(callback_query: CallbackQuery, state: FSMContext) -> None:
    await callback_query.message.delete()
    await state.clear()

def register_user_handlers(router: Router):
    router.message.register(start_deep_link, CommandStart(deep_link=True))
    router.message.register(start, CommandStart())
    router.message.register(random, Command("random"))
    router.message.register(handle_message_to_send, HandleMessageToSend.message)
    router.message.register(answer, F.reply_to_message)
    router.callback_query.register(clear, ClearCallbackData.filter())
    