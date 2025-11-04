from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.constants import BUTTONS, TEXTS
from app.db.mysql import mysql_conn_cursor
from app.repositories.mysql_user_data import MySQLUserDataRepository
from app.repositories.sqlite_logs import SQLiteLogsRepository
from app.services.factories import ServiceFactory


class IssueTokensStates(StatesGroup):
    waiting_user_id = State()
    waiting_app_id = State()
    waiting_amount = State()


class BalanceStates(StatesGroup):
    waiting_user_id = State()
    waiting_app_id = State()


class CreateUserStates(StatesGroup):
    waiting_user_id = State()
    waiting_app_id = State()


class IssueTokensHandler:
    """Хэндлер выдачи токенов, просмотра баланса и создания user_data.

    Содержит FSM-потоки: выдача токенов, баланс и создание записи пользователя
    (только через кнопку главного меню).
    """
    def __init__(
        self, router: Router, sqlite_sessionmaker: async_sessionmaker[AsyncSession]
    ):
        self.router = router
        self.sqlite_sm = sqlite_sessionmaker
        self._register_handlers()

    def _register_handlers(self):
        """Регистрация всех хэндлеров"""
        self.router.message.register(self.cmd_issue_tokens, Command("issue"))
        self.router.message.register(
            self.cmd_issue_tokens, F.text == BUTTONS.MAIN_ISSUE_TOKENS
        )
        self.router.message.register(
            self.process_user_id, IssueTokensStates.waiting_user_id
        )
        self.router.message.register(
            self.process_app_id, IssueTokensStates.waiting_app_id
        )
        self.router.message.register(
            self.process_amount, IssueTokensStates.waiting_amount
        )

        # /balance [user_id] [app_id]
        self.router.message.register(self.cmd_balance, Command("balance"))
        self.router.message.register(
            self.process_balance_user_id, BalanceStates.waiting_user_id
        )
        self.router.message.register(
            self.process_balance_app_id, BalanceStates.waiting_app_id
        )

        # create user via main menu button only
        self.router.message.register(
            self.cmd_create_user, F.text == BUTTONS.MAIN_CREATE_USER
        )
        self.router.message.register(
            self.process_create_user_user_id, CreateUserStates.waiting_user_id
        )
        self.router.message.register(
            self.process_create_user_app_id, CreateUserStates.waiting_app_id
        )

    async def cmd_issue_tokens(self, message: Message, state: FSMContext):
        """Начало процесса выдачи токенов"""
        await state.clear()
        await state.set_state(IssueTokensStates.waiting_user_id)

        await message.answer(
            TEXTS.ISSUE_TOKENS_START,
            parse_mode="HTML",
        )

    async def process_user_id(self, message: Message, state: FSMContext):
        """Обработка ввода user_id"""
        if not message.text:
            await message.answer(TEXTS.ISSUE_USER_ID_EMPTY)
            return
        user_id = message.text.strip()

        if not user_id:
            await message.answer(TEXTS.ISSUE_USER_ID_EMPTY)
            return

        await state.update_data(user_id=user_id)
        await state.set_state(IssueTokensStates.waiting_app_id)

        await message.answer(
            TEXTS.ISSUE_USER_ID_CONFIRMED.format(user_id=user_id),
            parse_mode="HTML",
        )

    async def process_app_id(self, message: Message, state: FSMContext):
        """Обработка ввода app_id"""
        if not message.text:
            await message.answer(TEXTS.ISSUE_APP_ID_EMPTY)
            return
        app_id = message.text.strip()

        if not app_id:
            await message.answer(TEXTS.ISSUE_APP_ID_EMPTY)
            return

        await state.update_data(app_id=app_id)
        await state.set_state(IssueTokensStates.waiting_amount)

        await message.answer(
            TEXTS.ISSUE_APP_ID_CONFIRMED.format(app_id=app_id),
            parse_mode="HTML",
        )

    async def process_amount(self, message: Message, state: FSMContext, chat_id: int):
        """Обработка ввода суммы и выдача токенов"""
        if not message.text:
            await message.answer(TEXTS.ISSUE_AMOUNT_NOT_INT)
            return
        try:
            amount = int(message.text.strip())
            if amount <= 0:
                await message.answer(TEXTS.ISSUE_AMOUNT_INVALID)
                return

            data = await state.get_data()
            user_id = data["user_id"]
            app_id = data["app_id"]
            await state.clear()

            # Выдача токенов
            async with mysql_conn_cursor() as (_, cur):
                mysql_user_data_repo = MySQLUserDataRepository(cur)

                async with self.sqlite_sm() as sqlite_session:
                    async with sqlite_session.begin():
                        sqlite_logs_repo = SQLiteLogsRepository(sqlite_session)

                        tokens_service = ServiceFactory.create_tokens_service(
                            user_data_repo=mysql_user_data_repo,
                            logs_repo=sqlite_logs_repo,
                        )

                        success = await tokens_service.issue_tokens(
                            user_id=user_id,
                            app_id=app_id,
                            amount=amount,
                            performed_by_chat_id=chat_id,
                        )

            if success:
                await message.answer(
                    TEXTS.ISSUE_SUCCESS.format(
                        user_id=user_id, app_id=app_id, amount=amount
                    ),
                    parse_mode="HTML",
                )
            else:
                await message.answer(TEXTS.ISSUE_NOT_FOUND)

        except ValueError:
            await message.answer(TEXTS.ISSUE_AMOUNT_NOT_INT)

    # ===== /balance =====
    async def cmd_balance(self, message: Message, state: FSMContext):
        """Команда /balance [user_id] [app_id]"""
        if not message.text:
            await message.answer(TEXTS.BALANCE_WRONG_FORMAT)
            return
        parts = message.text.split(maxsplit=2)
        if len(parts) == 3:
            # быстрый формат: /balance user_id app_id
            user_id = parts[1].strip()
            app_id = parts[2].strip()
            await self._send_balance(message, user_id, app_id)
            return
        # FSM
        await state.clear()
        await state.set_state(BalanceStates.waiting_user_id)
        await message.answer(TEXTS.BALANCE_START, parse_mode="HTML")

    async def process_balance_user_id(self, message: Message, state: FSMContext):
        if not message.text:
            await message.answer(TEXTS.BALANCE_USER_ID_EMPTY)
            return
        user_id = message.text.strip()
        if not user_id:
            await message.answer(TEXTS.BALANCE_USER_ID_EMPTY)
            return
        await state.update_data(user_id=user_id)
        await state.set_state(BalanceStates.waiting_app_id)
        await message.answer(
            TEXTS.BALANCE_USER_ID_CONFIRMED.format(user_id=user_id),
            parse_mode="HTML",
        )

    async def process_balance_app_id(self, message: Message, state: FSMContext):
        if not message.text:
            await message.answer(TEXTS.BALANCE_APP_ID_EMPTY)
            return
        app_id = message.text.strip()
        if not app_id:
            await message.answer(TEXTS.BALANCE_APP_ID_EMPTY)
            return
        data = await state.get_data()
        await state.clear()
        await self._send_balance(message, data["user_id"], app_id)

    # ===== Создание пользователя в user_data =====
    async def cmd_create_user(self, message: Message, state: FSMContext):
        await state.clear()
        await state.set_state(CreateUserStates.waiting_user_id)
        await message.answer(TEXTS.CREATE_USER_START, parse_mode="HTML")

    async def process_create_user_user_id(self, message: Message, state: FSMContext):
        if not message.text:
            await message.answer(TEXTS.CREATE_USER_USER_ID_EMPTY)
            return
        user_id = message.text.strip()
        if not user_id:
            await message.answer(TEXTS.CREATE_USER_USER_ID_EMPTY)
            return
        await state.update_data(user_id=user_id)
        await state.set_state(CreateUserStates.waiting_app_id)
        await message.answer(
            TEXTS.CREATE_USER_USER_ID_CONFIRMED.format(user_id=user_id),
            parse_mode="HTML",
        )

    async def process_create_user_app_id(self, message: Message, state: FSMContext):
        if not message.text:
            await message.answer(TEXTS.CREATE_USER_APP_ID_EMPTY)
            return
        app_id = message.text.strip()
        if not app_id:
            await message.answer(TEXTS.CREATE_USER_APP_ID_EMPTY)
            return

        data = await state.get_data()
        await state.clear()

        async with mysql_conn_cursor() as (_, cur):
            repo = MySQLUserDataRepository(cur)
            existing = await repo.get_user_app(data["user_id"], app_id)
            if existing:
                await message.answer(TEXTS.CREATE_USER_ALREADY_EXISTS)
                return
            try:
                ok = await repo.create_user(data["user_id"], app_id, 0)
            except Exception:
                ok = False
        if ok:
            await message.answer(
                TEXTS.CREATE_USER_SUCCESS.format(
                    user_id=data["user_id"], app_id=app_id
                ),
                parse_mode="HTML",
            )
        else:
            await message.answer(TEXTS.CREATE_USER_ERROR)

    async def _send_balance(self, message: Message, user_id: str, app_id: str):
        async with mysql_conn_cursor() as (conn, cur):
            mysql_user_data_repo = MySQLUserDataRepository(cur)
            tokens_service = ServiceFactory.create_tokens_service(
                user_data_repo=mysql_user_data_repo,
                logs_repo=None,
            )
            balance = await tokens_service.get_balance(user_id, app_id)
        if balance is None:
            await message.answer(TEXTS.BALANCE_NOT_FOUND)
        else:
            await message.answer(
                TEXTS.BALANCE_RESULT.format(
                    user_id=user_id, app_id=app_id, balance=balance
                ),
                parse_mode="HTML",
            )
