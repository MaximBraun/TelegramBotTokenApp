from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.constants import BUTTONS, CALLBACK


def apps_list_keyboard(apps: list[dict]) -> InlineKeyboardMarkup:
    """Клавиатура со списком приложений"""
    buttons = []
    for app in apps:
        app_id = app["application_id"]
        name = app["name"][:30]  # Обрезаем длинные названия
        tokens_status = "✅" if app["available_tokens"] > 0 else "❌"

        buttons.append(
            [
                InlineKeyboardButton(
                    text=f"{tokens_status} {name}",
                    callback_data=f"{CALLBACK.APP_VIEW_PREFIX}{app_id}",
                )
            ]
        )

    buttons.append(
        [
            InlineKeyboardButton(
                text=BUTTONS.APPS_REFRESH, callback_data=CALLBACK.APPS_LIST
            )
        ]
    )

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def app_actions_keyboard(app_id: str, available_tokens: int) -> InlineKeyboardMarkup:
    """Клавиатура действий с приложением"""
    buttons = []
    if available_tokens > 0:
        buttons.append(
            [
                InlineKeyboardButton(
                    text=BUTTONS.APP_DISABLE,
                    callback_data=f"{CALLBACK.APP_DISABLE_PREFIX}{app_id}",
                )
            ]
        )
    else:
        buttons.append(
            [
                InlineKeyboardButton(
                    text=BUTTONS.APP_ENABLE,
                    callback_data=f"{CALLBACK.APP_ENABLE_MENU_PREFIX}{app_id}",
                )
            ]
        )

    buttons.append(
        [InlineKeyboardButton(text=BUTTONS.APP_BACK, callback_data=CALLBACK.APPS_LIST)]
    )

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def enable_options_keyboard(app_id: str) -> InlineKeyboardMarkup:
    """Клавиатура выбора способа включения токенов"""
    buttons = [
        [
            InlineKeyboardButton(
                text=BUTTONS.APP_ENABLE_RESTORE,
                callback_data=f"{CALLBACK.APP_ENABLE_RESTORE_PREFIX}{app_id}",
            )
        ],
        [
            InlineKeyboardButton(
                text=BUTTONS.APP_ENABLE_MANUAL,
                callback_data=f"{CALLBACK.APP_ENABLE_MANUAL_PREFIX}{app_id}",
            )
        ],
        [
            InlineKeyboardButton(
                text=BUTTONS.APP_BACK_TO_VIEW,
                callback_data=f"{CALLBACK.APP_VIEW_PREFIX}{app_id}",
            )
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
