from .base import BaseEntity
from typing import List, Self
from .user import UserEntity
from pymongo.collection import ObjectId
from pymongo.database import Database
from aiogram import Bot
from aiogram.types import Message

from aiogram.fsm.context import FSMContext
from aiogram.enums.content_type import ContentType

from utils import escape

import os
import asyncio

class MessageEntity(BaseEntity):

    fields: List[str] = ["content", "sender_id", "receiver_id", "message_reply_id"]

    def __init__(
        self, 
        sender_id: UserEntity,
        receiver_id: UserEntity,
        _id: ObjectId = None,
        message_reply_id: int = None,
        content: str = None,
        sticker_id: int = None,
        video_id: int = None,
        video_note_id: int = None,
        voice_id: int = None,
        photo_id: int = None
    ):
        self._id = _id
        self.sender_id = sender_id
        self.receiver_id = receiver_id
        self.content = escape(content) if content else None
        self.message_reply_id = message_reply_id
        self.sticker_id = sticker_id
        self.video_id = video_id
        self.video_note_id = video_note_id
        self.voice_id = voice_id
        self.photo_id = photo_id

    def from_message(self, message: Message) -> None:
        if message.content_type == ContentType.TEXT:
            self.content = escape(message.text)
        elif message.content_type == ContentType.PHOTO:
            self.photo_id = message.photo[0].file_id
            self.content = message.caption
        elif message.content_type == ContentType.VIDEO:
            self.video_id = message.video.file_id
            self.content = message.caption
        elif message.content_type == ContentType.VOICE:
            self.voice_id = message.voice.file_id
        elif message.content_type == ContentType.VIDEO_NOTE:
            self.video_note_id = message.video_note.file_id
        elif message.content_type == ContentType.STICKER:
            self.sticker_id = message.sticker.file_id

    async def animation(self, bot: Bot, chat_id: int, state: FSMContext) -> None:
        await state.set_data({"blocked":True})
        message = await bot.send_message(chat_id=chat_id, text="💌")
        await asyncio.sleep(int(os.getenv("ANIMATION_DURATION")))
        await message.edit_text("💌 Сообщение доставлено\\!")
        await state.clear()

    async def generate_response(self, bot: Bot, db: Database) -> Message:
        admin_id = int(os.getenv("ADMIN_ID"))
        response = (
            "💌 Вам пришло новое сообщение\\!\n\n"
            f"> {self.content + "\n\n" if self.content else str()}"
            "_Чтобы ответить свайпни влево, если это фото, видео или стикер то свайпи это_"
        )
        if admin_id == self.receiver_id:
            receiver = await UserEntity.get_by_params(db.users, {"telegram_id":self.receiver_id})
            response += f"\nСообщение пришло от\\: *{escape(receiver.display_name)}*"
        return await bot.send_message(chat_id=self.receiver_id, text=response)

    async def send(self, bot: Bot, state: FSMContext, db: Database) -> None:
        asyncio.ensure_future(self.animation(bot, self.sender_id, state))
        if self.content and not self.video_id and not self.photo_id:
            self.message_reply_id = (await self.generate_response(bot, db)).message_id
        elif self.video_id:
            reply_message = await self.generate_response(bot, db)
            self.message_reply_id = (await reply_message.reply_video(
                video=self.video_id
            )).message_id
        elif self.video_note_id:
            reply_message = await self.generate_response(bot, db)
            self.message_reply_id = (await reply_message.reply_video_note(
                video_note=self.video_note_id
            )).message_id
        elif self.voice_id:
            reply_message = await self.generate_response(bot, db)
            self.message_reply_id = (await reply_message.reply_voice(
                voice=self.voice_id
            )).message_id
        elif self.sticker_id:
            reply_message = await self.generate_response(bot, db)
            self.message_reply_id = (await reply_message.reply_sticker(
                sticker=self.sticker_id
            )).message_id
        elif self.photo_id:
            reply_message = await self.generate_response(bot, db)
            self.message_reply_id = (await reply_message.reply_photo(
                photo=self.photo_id
            )).message_id