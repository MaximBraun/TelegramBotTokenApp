from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.repositories.sqlite_auth import SQLiteAuthRepository
from app.services.factories import ServiceFactory


class AuthMiddleware(BaseMiddleware):
    """Middleware авторизации.

    Проверяет доступ пользователя по спискам админов/разрешённых и данным SQLite.
    Прокидывает `chat_id` в контекст `data` для использования в хэндлерах.
    """
    def __init__(
        self,
        sqlite_sessionmaker: async_sessionmaker[AsyncSession],
        admin_chat_ids: list[int],
        allowed_chat_ids: list[int],
    ) -> None:
        self.sqlite_sm = sqlite_sessionmaker
        self.admin_chat_ids = admin_chat_ids
        self.allowed_chat_ids = allowed_chat_ids

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        """Проверяет права доступа и передаёт управление целевому хэндлеру.

        Возвращает результат выполнения хэндлера или прерывает обработку,
        отправив сообщение об отсутствии доступа.
        """
        chat_id = None
        if isinstance(event, Message):
            chat_id = event.chat.id
        elif isinstance(event, CallbackQuery):
            if event.message:
                chat_id = event.message.chat.id
            elif event.from_user:
                chat_id = event.from_user.id

        if chat_id is None:
            return await handler(event, data)

        async with self.sqlite_sm() as session:
            sqlite_auth_repo = SQLiteAuthRepository(session)
            auth_service = ServiceFactory.create_auth_service(
                sqlite_auth_repo,
                self.admin_chat_ids,
                self.allowed_chat_ids,
            )

            if not await auth_service.is_allowed(chat_id):
                if isinstance(event, Message):
                    await event.answer("❌ У вас нет доступа к этому боту.")
                elif isinstance(event, CallbackQuery):
                    await event.answer("❌ У вас нет доступа.", show_alert=True)
                return

        data["chat_id"] = chat_id

        return await handler(event, data)
