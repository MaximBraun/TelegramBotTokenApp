from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, InaccessibleMessage, Message
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.constants import BUTTONS, CALLBACK, TEXTS
from app.services.factories import ServiceFactory
from app.services.logs_export_service import LogsExportService


class AdminUsersHandler:
    """Хэндлер админских операций (добавление/удаление/список пользователей, логи).

    Доступ только для администраторов. Логи экспортируются через отдельный сервис.
    """
    def __init__(
        self,
        router: Router,
        sqlite_sessionmaker: async_sessionmaker[AsyncSession],
        admin_chat_ids: list[int],
        allowed_chat_ids: list[int],
    ):
        self.router = router
        self.sqlite_sm = sqlite_sessionmaker
        self.admin_chat_ids = admin_chat_ids
        self.allowed_chat_ids = allowed_chat_ids
        self.logs_export_service = LogsExportService(sqlite_sessionmaker)
        self._register_handlers()

    def _register_handlers(self):
        """Регистрация всех хэндлеров"""
        self.router.message.register(self.cmd_admin, Command("admin"))
        self.router.message.register(self.cmd_add_user, Command("add_user"))
        self.router.message.register(self.cmd_remove_user, Command("remove_user"))
        self.router.message.register(self.cmd_list_users, Command("list_users"))
        self.router.message.register(self.cmd_list_users, F.text == BUTTONS.ADMIN_USERS)
        self.router.callback_query.register(
            self.cb_admin_add_user, F.data == CALLBACK.ADMIN_ADD_USER
        )
        self.router.callback_query.register(
            self.cb_admin_remove_user, F.data == CALLBACK.ADMIN_REMOVE_USER
        )
        self.router.callback_query.register(
            self.cb_admin_list_users, F.data == CALLBACK.ADMIN_LIST_USERS
        )
        self.router.callback_query.register(
            self.cb_admin_logs, F.data == CALLBACK.ADMIN_LOGS
        )

    async def _ensure_admin(self, chat_id: int) -> bool:
        async with self.sqlite_sm() as session:
            async with session.begin():
                from app.repositories.sqlite_auth import SQLiteAuthRepository

                sqlite_auth_repo = SQLiteAuthRepository(session)
                auth_service_local = ServiceFactory.create_auth_service(
                    sqlite_auth_repo,
                    self.admin_chat_ids,
                    self.allowed_chat_ids,
                )
                return await auth_service_local.is_admin(chat_id)

    async def cmd_admin(self, message: Message, chat_id: int, state: FSMContext):
        """Отобразить админ-меню (только для админов)"""
        await state.clear()
        if not await self._ensure_admin(chat_id):
            await message.answer(TEXTS.NO_ACCESS)
            return
        from app.bot.keyboards.common import admin_menu_keyboard

        await message.answer(
            TEXTS.ADMIN_MENU,
            reply_markup=admin_menu_keyboard(),
            parse_mode="HTML",
        )

    async def cb_admin_add_user(self, callback: CallbackQuery, chat_id: int):
        if not await self._ensure_admin(chat_id):
            await callback.answer(TEXTS.ADMIN_NO_ACCESS, show_alert=True)
            return
        await callback.answer()
        if not callback.message or isinstance(callback.message, InaccessibleMessage):
            return
        await callback.message.answer(
            TEXTS.ADMIN_ADD_USER_INFO,
            parse_mode="HTML",
        )

    async def cb_admin_remove_user(self, callback: CallbackQuery, chat_id: int):
        if not await self._ensure_admin(chat_id):
            await callback.answer(TEXTS.ADMIN_NO_ACCESS, show_alert=True)
            return
        await callback.answer()
        if not callback.message or isinstance(callback.message, InaccessibleMessage):
            return
        await callback.message.answer(
            TEXTS.ADMIN_REMOVE_USER_INFO,
            parse_mode="HTML",
        )

    async def cb_admin_list_users(self, callback: CallbackQuery, chat_id: int):
        if not await self._ensure_admin(chat_id):
            await callback.answer(TEXTS.ADMIN_NO_ACCESS, show_alert=True)
            return
        await callback.answer()
        if not callback.message or isinstance(callback.message, InaccessibleMessage):
            return
        await self.cmd_list_users(callback.message, chat_id)

    async def cb_admin_logs(self, callback: CallbackQuery, chat_id: int):
        """Скачать логи (два CSV-файла: toggle и issue)"""
        if not await self._ensure_admin(chat_id):
            await callback.answer(TEXTS.ADMIN_NO_ACCESS, show_alert=True)
            return
        await callback.answer()

        path_toggle = await self.logs_export_service.export_toggle_logs()
        path_issue = await self.logs_export_service.export_issue_logs()

        if not callback.message or isinstance(callback.message, InaccessibleMessage):
            return
        await callback.message.answer_document(
            FSInputFile(path_toggle), caption=TEXTS.ADMIN_LOGS_TOGGLE_CAPTION
        )
        await callback.message.answer_document(
            FSInputFile(path_issue), caption=TEXTS.ADMIN_LOGS_ISSUE_CAPTION
        )

    async def cmd_add_user(self, message: Message, chat_id: int, state: FSMContext):
        """Добавить пользователя: /add_user <chat_id> <role>"""
        await state.clear()
        if not await self._ensure_admin(chat_id):
            await message.answer(TEXTS.NO_ACCESS)
            return

        if not message.text:
            await message.answer(
                TEXTS.ADMIN_ADD_USER_WRONG_FORMAT,
                parse_mode="HTML",
            )
            return
        parts = message.text.split(maxsplit=2)
        if len(parts) < 3:
            await message.answer(
                TEXTS.ADMIN_ADD_USER_WRONG_FORMAT,
                parse_mode="HTML",
            )
            return

        try:
            user_chat_id = int(parts[1])
            role = parts[2].strip().lower()

            if role not in ("admin", "user"):
                await message.answer(TEXTS.ADMIN_ADD_USER_WRONG_ROLE)
                return

            async with self.sqlite_sm() as session:
                async with session.begin():
                    from app.repositories.sqlite_auth import SQLiteAuthRepository

                    sqlite_auth_repo = SQLiteAuthRepository(session)
                    auth_service_local = ServiceFactory.create_auth_service(
                        sqlite_auth_repo,
                        self.admin_chat_ids,
                        self.allowed_chat_ids,
                    )
                    await auth_service_local.add_user(user_chat_id, role)

            await message.answer(
                TEXTS.ADMIN_ADD_USER_SUCCESS.format(chat_id=user_chat_id, role=role),
                parse_mode="HTML",
            )

        except ValueError:
            await message.answer(TEXTS.ADMIN_ADD_USER_CHAT_ID_INVALID)

    async def cmd_remove_user(self, message: Message, chat_id: int, state: FSMContext):
        """Удалить пользователя: /remove_user <chat_id>"""
        await state.clear()
        if not await self._ensure_admin(chat_id):
            await message.answer(TEXTS.NO_ACCESS)
            return

        if not message.text:
            await message.answer(
                TEXTS.ADMIN_REMOVE_USER_WRONG_FORMAT,
                parse_mode="HTML",
            )
            return
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            await message.answer(
                TEXTS.ADMIN_REMOVE_USER_WRONG_FORMAT,
                parse_mode="HTML",
            )
            return

        try:
            user_chat_id = int(parts[1])

            async with self.sqlite_sm() as session:
                async with session.begin():
                    from app.repositories.sqlite_auth import SQLiteAuthRepository

                    sqlite_auth_repo = SQLiteAuthRepository(session)
                    auth_service_local = ServiceFactory.create_auth_service(
                        sqlite_auth_repo,
                        self.admin_chat_ids,
                        self.allowed_chat_ids,
                    )
                    await auth_service_local.remove_user(user_chat_id)

            await message.answer(
                TEXTS.ADMIN_REMOVE_USER_SUCCESS.format(chat_id=user_chat_id),
                parse_mode="HTML",
            )

        except ValueError:
            await message.answer(TEXTS.ADMIN_REMOVE_USER_CHAT_ID_INVALID)

    async def cmd_list_users(
        self, message: Message, chat_id: int, state: FSMContext | None = None
    ):
        """Список пользователей"""
        if state is not None:
            await state.clear()
        if not await self._ensure_admin(chat_id):
            await message.answer(TEXTS.NO_ACCESS)
            return

        async with self.sqlite_sm() as session:
            async with session.begin():
                from app.repositories.sqlite_auth import SQLiteAuthRepository

                sqlite_auth_repo = SQLiteAuthRepository(session)
                auth_service_local = ServiceFactory.create_auth_service(
                    sqlite_auth_repo,
                    self.admin_chat_ids,
                    self.allowed_chat_ids,
                )
                users = await auth_service_local.list_users()

        if not users:
            await message.answer(TEXTS.ADMIN_LIST_USERS_EMPTY)
            return

        text = TEXTS.ADMIN_LIST_USERS_HEADER.format(count=len(users))
        for user in users:
            text += TEXTS.ADMIN_LIST_USERS_ITEM.format(
                chat_id=user["chat_id"],
                role=user["role"],
                created_at=user["created_at"],
            )

        await message.answer(text, parse_mode="HTML")
