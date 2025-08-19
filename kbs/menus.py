from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup

from filters.callback_data import ClearCallbackData

def clear_menu() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="☁️ Отменить", callback_data=ClearCallbackData())
    kb.adjust(1)
    return kb.as_markup()