from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config.settings import get_settings
from app.repositories.sqlite_auth import SQLiteAuthRepository


async def seed_allowed_users(
    sqlite_sessionmaker: async_sessionmaker[AsyncSession],
) -> None:
    settings = get_settings()
    admin_ids = settings.security.admin_chat_ids or []
    allowed_ids = settings.security.allowed_chat_ids or []

    async with sqlite_sessionmaker() as session:
        async with session.begin():
            repo = SQLiteAuthRepository(session)
            # сначала админы
            for chat_id in admin_ids:
                await repo.add_user(chat_id, "admin")
            # затем разрешённые пользователи (не дублируем админов)
            for chat_id in allowed_ids:
                if chat_id in admin_ids:
                    continue
                await repo.add_user(chat_id, "user")
