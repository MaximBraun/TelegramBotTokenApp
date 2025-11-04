from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InaccessibleMessage, Message
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.bot.keyboards.apps import (
    app_actions_keyboard,
    apps_list_keyboard,
    enable_options_keyboard,
)
from app.constants import BUTTONS, CALLBACK, EMOJI, LIMITS, TEXTS
from app.db.mysql import mysql_conn_cursor
from app.repositories.mysql_apps import MySQLApplicationsRepository
from app.repositories.sqlite_logs import SQLiteLogsRepository
from app.repositories.sqlite_tokens_backup import SQLiteTokensBackupRepository
from app.services.factories import ServiceFactory
from app.utils.text import format_app_item, split_text


class EnableTokensManual(StatesGroup):
    waiting_value = State()


class SearchApp(StatesGroup):
    waiting_app_id = State()


class AppsHandler:
    """Хэндлер команд и коллбэков, связанных с приложениями.

    Отвечает за вывод списка приложений, просмотр детали и операции
    включения/отключения токенов (через сервисы и репозитории).
    """
    def __init__(
        self, router: Router, sqlite_sessionmaker: async_sessionmaker[AsyncSession]
    ):
        self.router = router
        self.sqlite_sm = sqlite_sessionmaker
        self._register_handlers()

    def _register_handlers(self):
        """Регистрация всех хэндлеров в роутере"""
        self.router.message.register(self.cmd_start, Command("start"))
        self.router.message.register(self.cmd_info, Command("info"))
        self.router.message.register(self.cmd_apps, Command("apps"))
        self.router.message.register(self.cmd_apps, F.text == BUTTONS.MAIN_APPS)
        self.router.message.register(self.cmd_search, Command("search"))

        self.router.callback_query.register(
            self.callback_apps_list, F.data == CALLBACK.APPS_LIST
        )
        self.router.callback_query.register(
            self.callback_app_view, F.data.startswith(CALLBACK.APP_VIEW_PREFIX)
        )
        self.router.callback_query.register(
            self.callback_app_disable, F.data.startswith(CALLBACK.APP_DISABLE_PREFIX)
        )
        self.router.callback_query.register(
            self.callback_app_enable_menu,
            F.data.startswith(CALLBACK.APP_ENABLE_MENU_PREFIX),
        )
        self.router.callback_query.register(
            self.callback_app_enable_restore,
            F.data.startswith(CALLBACK.APP_ENABLE_RESTORE_PREFIX),
        )
        self.router.callback_query.register(
            self.callback_app_enable_manual_start,
            F.data.startswith(CALLBACK.APP_ENABLE_MANUAL_PREFIX),
        )
        self.router.message.register(
            self.process_manual_value, EnableTokensManual.waiting_value
        )
        self.router.message.register(
            self.process_search_app_id, SearchApp.waiting_app_id
        )

    async def _safe_edit(
        self,
        callback: CallbackQuery,
        text: str,
        reply_markup=None,
        parse_mode: str = "HTML",
    ):
        if not callback.message or isinstance(callback.message, InaccessibleMessage):
            return
        try:
            if callback.message.html_text == text and reply_markup is not None:
                await callback.answer(TEXTS.LIST_UPTODATE)
                return
            await callback.message.edit_text(
                text, reply_markup=reply_markup, parse_mode=parse_mode
            )
        except TelegramBadRequest as e:
            if "message is not modified" in str(e).lower():
                await callback.answer(TEXTS.LIST_UPTODATE)
            else:
                raise

    async def cmd_start(self, message: Message, state: FSMContext):
        """Команда /start - приветствие"""
        await state.clear()
        from app.bot.keyboards.common import main_menu_keyboard

        await message.answer(
            TEXTS.START_WELCOME,
            reply_markup=main_menu_keyboard(),
            parse_mode="HTML",
        )

    async def cmd_info(self, message: Message, state: FSMContext):
        """Команда /info - информация о командах и кнопках"""
        await state.clear()
        from app.bot.keyboards.common import main_menu_keyboard

        await message.answer(
            TEXTS.INFO_TEXT,
            reply_markup=main_menu_keyboard(),
            parse_mode="HTML",
        )

    async def _show_apps_list(self, message_or_query: Message | CallbackQuery):
        """Показать список всех приложений"""
        async with mysql_conn_cursor() as (_, cur):
            mysql_apps_repo = MySQLApplicationsRepository(cur)
            apps_service = ServiceFactory.create_apps_service_readonly(mysql_apps_repo)
            apps = await apps_service.list_applications(limit=None)

        if not apps:
            text = TEXTS.NO_APPS
            if isinstance(message_or_query, Message):
                await message_or_query.answer(text)
            else:
                await self._safe_edit(message_or_query, text)
            return

        header = TEXTS.APPS_LIST_HEADER.format(emoji=EMOJI.APPS, count=len(apps))
        item_lines = [
            format_app_item(app["name"], app["application_id"], app["available_tokens"])
            for app in apps
        ]
        chunks = split_text(header, item_lines)
        keyboard = apps_list_keyboard(apps)

        if isinstance(message_or_query, Message):
            for i, chunk in enumerate(chunks):
                if i == len(chunks) - 1:
                    await message_or_query.answer(
                        chunk, reply_markup=keyboard, parse_mode="HTML"
                    )
                else:
                    await message_or_query.answer(chunk, parse_mode="HTML")
        else:
            if len(chunks) == 1:
                await self._safe_edit(
                    message_or_query,
                    chunks[0],
                    reply_markup=keyboard,
                    parse_mode="HTML",
                )
            else:
                await self._safe_edit(message_or_query, chunks[0], parse_mode="HTML")
                remaining_chunks = chunks[1:]
                for i, chunk in enumerate(remaining_chunks):
                    is_last = i == len(remaining_chunks) - 1
                    if is_last:
                        msg = message_or_query.message
                        if msg and not isinstance(msg, InaccessibleMessage):
                            await msg.answer(
                                chunk, reply_markup=keyboard, parse_mode="HTML"
                            )
                    else:
                        msg = message_or_query.message
                        if msg and not isinstance(msg, InaccessibleMessage):
                            await msg.answer(chunk, parse_mode="HTML")

    async def cmd_apps(self, message: Message, state: FSMContext):
        """Команда /apps - показать список приложений"""
        await state.clear()
        await self._show_apps_list(message)

    async def callback_apps_list(self, callback: CallbackQuery, state: FSMContext):
        """Callback для обновления списка приложений"""
        await state.clear()
        await callback.answer()
        await self._show_apps_list(callback)

    async def _show_app_details(self, message: Message | CallbackQuery, app_id: str):
        """Показать детали приложения с кнопками управления"""
        async with mysql_conn_cursor() as (_, cur):
            mysql_apps_repo = MySQLApplicationsRepository(cur)
            apps_service = ServiceFactory.create_apps_service_readonly(mysql_apps_repo)
            app = await apps_service.get_by_application_id(app_id)

        if not app:
            text = TEXTS.APP_NOT_FOUND
            if isinstance(message, Message):
                await message.answer(text)
            else:
                await self._safe_edit(message, text)
            return

        text = TEXTS.APP_DETAILS_HEADER.format(emoji=EMOJI.APPS, name=app["name"])
        text += TEXTS.APP_DETAILS_APP_ID.format(app_id=app["application_id"])
        status = (
            TEXTS.APP_TOKENS_ENABLED
            if app["available_tokens"] > 0
            else TEXTS.APP_TOKENS_DISABLED
        )
        text += TEXTS.APP_DETAILS_TOKENS.format(
            count=app["available_tokens"], status=status
        )

        keyboard = app_actions_keyboard(app["application_id"], app["available_tokens"])

        if isinstance(message, Message):
            await message.answer(text, reply_markup=keyboard, parse_mode="HTML")
        else:
            await self._safe_edit(
                message, text, reply_markup=keyboard, parse_mode="HTML"
            )

    async def callback_app_view(self, callback: CallbackQuery, state: FSMContext):
        """Просмотр конкретного приложения"""
        await state.clear()
        await callback.answer()

        if not callback.data:
            return
        app_id = callback.data.split(":")[-1]
        await self._show_app_details(callback, app_id)

    async def callback_app_disable(
        self, callback: CallbackQuery, chat_id: int, state: FSMContext
    ):
        """Отключение токенов приложения"""
        await state.clear()
        await callback.answer()

        if not callback.data:
            return
        app_id = callback.data.split(":")[-1]

        async with mysql_conn_cursor() as (_, cur):
            mysql_apps_repo = MySQLApplicationsRepository(cur)

            async with self.sqlite_sm() as sqlite_session:
                async with sqlite_session.begin():
                    sqlite_logs_repo = SQLiteLogsRepository(sqlite_session)
                    sqlite_backup_repo = SQLiteTokensBackupRepository(sqlite_session)

                    apps_service = ServiceFactory.create_apps_service(
                        apps_repo=mysql_apps_repo,
                        logs_repo=sqlite_logs_repo,
                        backup_repo=sqlite_backup_repo,
                    )

                    success = await apps_service.disable_tokens(
                        app_id, performed_by_chat_id=chat_id
                    )

        if success:
            await callback.answer(TEXTS.APP_DISABLE_SUCCESS, show_alert=True)
            await self._show_app_details(callback, app_id)
        else:
            await callback.answer(TEXTS.APP_DISABLE_ERROR, show_alert=True)

    async def callback_app_enable_menu(
        self, callback: CallbackQuery, state: FSMContext
    ):
        """Меню выбора способа включения токенов"""
        await state.clear()
        await callback.answer()

        if not callback.data:
            return
        app_id = callback.data.split(":")[-1]

        async with mysql_conn_cursor() as (_, cur):
            mysql_apps_repo = MySQLApplicationsRepository(cur)
            app = await mysql_apps_repo.get_by_application_id(app_id)

        if not app:
            await self._safe_edit(callback, TEXTS.APP_NOT_FOUND)
            return

        text = TEXTS.APP_DETAILS_HEADER.format(emoji=EMOJI.APPS, name=app["name"])
        text += TEXTS.APP_ENABLE_CHOOSE

        keyboard = enable_options_keyboard(app_id)
        await self._safe_edit(callback, text, reply_markup=keyboard, parse_mode="HTML")

    async def callback_app_enable_restore(
        self, callback: CallbackQuery, chat_id: int, state: FSMContext
    ):
        """Восстановление предыдущего значения токенов"""
        await state.clear()
        await callback.answer()

        if not callback.data:
            return
        app_id = callback.data.split(":")[-1]

        async with mysql_conn_cursor() as (_, cur):
            mysql_apps_repo = MySQLApplicationsRepository(cur)

            async with self.sqlite_sm() as sqlite_session:
                async with sqlite_session.begin():
                    sqlite_logs_repo = SQLiteLogsRepository(sqlite_session)
                    sqlite_backup_repo = SQLiteTokensBackupRepository(sqlite_session)

                    apps_service = ServiceFactory.create_apps_service(
                        apps_repo=mysql_apps_repo,
                        logs_repo=sqlite_logs_repo,
                        backup_repo=sqlite_backup_repo,
                    )

                    success, message = await apps_service.enable_tokens_restore(
                        app_id, performed_by_chat_id=chat_id
                    )

        if success:
            await callback.answer(message, show_alert=True)
            await self._show_app_details(callback, app_id)
        else:
            await callback.answer(f"{EMOJI.FAIL} {message}", show_alert=True)

    async def callback_app_enable_manual_start(
        self, callback: CallbackQuery, state: FSMContext
    ):
        """Начало процесса ручного ввода значения токенов"""
        await callback.answer()

        if not callback.data:
            return
        app_id = callback.data.split(":")[-1]

        await state.update_data(app_id=app_id)
        await state.set_state(EnableTokensManual.waiting_value)

        await self._safe_edit(
            callback,
            TEXTS.ENABLE_MANUAL_PROMPT.format(max_value=LIMITS.MAX_TOKEN_VALUE),
        )

    async def process_manual_value(
        self, message: Message, state: FSMContext, chat_id: int
    ):
        """Обработка введённого значения токенов"""
        if not message.text:
            await message.answer(TEXTS.ENABLE_MANUAL_NOT_INT)
            return
        try:
            value = int(message.text)
            if LIMITS.MAX_TOKEN_VALUE < value or value <= 0:
                await message.answer(
                    TEXTS.ENABLE_MANUAL_INVALID.format(max_value=LIMITS.MAX_TOKEN_VALUE)
                )
                return

            data = await state.get_data()
            app_id = data["app_id"]
            await state.clear()

            async with mysql_conn_cursor() as (_, cur):
                mysql_apps_repo = MySQLApplicationsRepository(cur)

                async with self.sqlite_sm() as sqlite_session:
                    async with sqlite_session.begin():
                        sqlite_logs_repo = SQLiteLogsRepository(sqlite_session)
                        sqlite_backup_repo = SQLiteTokensBackupRepository(
                            sqlite_session
                        )

                        apps_service = ServiceFactory.create_apps_service(
                            apps_repo=mysql_apps_repo,
                            logs_repo=sqlite_logs_repo,
                            backup_repo=sqlite_backup_repo,
                        )

                        success = await apps_service.enable_tokens_manual(
                            app_id, value, performed_by_chat_id=chat_id
                        )

            if success:
                await message.answer(TEXTS.ENABLE_MANUAL_SUCCESS.format(value=value))
            else:
                await message.answer(TEXTS.ENABLE_MANUAL_ERROR)

        except ValueError:
            await message.answer(TEXTS.ENABLE_MANUAL_NOT_INT)

    async def cmd_search(
        self, message: Message, command: CommandObject, state: FSMContext
    ):
        """Поиск приложения по application_id"""
        await state.clear()

        # Если application_id передан как аргумент команды
        if command.args and command.args.strip():
            app_id = command.args.strip()
            await self._show_app_details(message, app_id)
        else:
            # Запрашиваем application_id через FSM
            await state.set_state(SearchApp.waiting_app_id)
            await message.answer(TEXTS.SEARCH_ENTER_APP_ID, parse_mode="HTML")

    async def process_search_app_id(self, message: Message, state: FSMContext):
        """Обработка ввода application_id для поиска"""
        if not message.text:
            await message.answer(TEXTS.SEARCH_APP_ID_EMPTY)
            return
        app_id = message.text.strip()

        if not app_id:
            await message.answer(TEXTS.SEARCH_APP_ID_EMPTY)
            return

        await state.clear()
        await self._show_app_details(message, app_id)
