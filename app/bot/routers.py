from aiogram import Router
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.bot.handlers.admin_users import AdminUsersHandler
from app.bot.handlers.apps import AppsHandler
from app.bot.handlers.issue_tokens import IssueTokensHandler


def setup_routers(
    sqlite_sessionmaker: async_sessionmaker[AsyncSession],
    admin_chat_ids: list[int],
    allowed_chat_ids: list[int],
) -> Router:
    """Настройка всех роутеров и хэндлеров"""
    main_router = Router()

    AppsHandler(main_router, sqlite_sessionmaker)
    IssueTokensHandler(main_router, sqlite_sessionmaker)
    AdminUsersHandler(
        main_router,
        sqlite_sessionmaker,
        admin_chat_ids=admin_chat_ids,
        allowed_chat_ids=allowed_chat_ids,
    )

    return main_router
