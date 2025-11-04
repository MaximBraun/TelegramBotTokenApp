from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from app.constants import BUTTONS, CALLBACK


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=BUTTONS.MAIN_APPS),
                KeyboardButton(text=BUTTONS.MAIN_ISSUE_TOKENS),
            ],
            [
                KeyboardButton(text=BUTTONS.MAIN_CREATE_USER),
            ],
        ],
        resize_keyboard=True,
    )
    return keyboard


def admin_menu_keyboard() -> InlineKeyboardMarkup:
    """Админ-меню: инлайн-кнопки с аккуратными подписями"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=BUTTONS.ADMIN_ADD_USER,
                    callback_data=CALLBACK.ADMIN_ADD_USER,
                ),
                InlineKeyboardButton(
                    text=BUTTONS.ADMIN_REMOVE_USER,
                    callback_data=CALLBACK.ADMIN_REMOVE_USER,
                ),
            ],
            [
                InlineKeyboardButton(
                    text=BUTTONS.ADMIN_LIST_USERS,
                    callback_data=CALLBACK.ADMIN_LIST_USERS,
                ),
                InlineKeyboardButton(
                    text=BUTTONS.ADMIN_LOGS, callback_data=CALLBACK.ADMIN_LOGS
                ),
            ],
        ]
    )
