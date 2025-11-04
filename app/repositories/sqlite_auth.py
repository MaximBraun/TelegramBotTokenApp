from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.bot_user import BotUser


class SQLiteAuthRepository:
    """Репозиторий управления списком пользователей/ролей в SQLite."""
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_user(self, chat_id: int) -> dict[str, Any] | None:
        """Возвращает пользователя по chat_id или None."""
        stmt = select(BotUser).where(BotUser.chat_id == chat_id)
        res = await self.session.execute(stmt)
        obj = res.scalar_one_or_none()
        return (
            {
                "id": obj.id,
                "chat_id": obj.chat_id,
                "role": obj.role,
                "created_at": obj.created_at,
            }
            if obj
            else None
        )

    async def add_user(self, chat_id: int, role: str) -> None:
        """Добавляет пользователя, если ещё не существует."""
        res = await self.session.execute(
            select(BotUser).where(BotUser.chat_id == chat_id)
        )
        obj = res.scalar_one_or_none()
        if obj:
            return
        self.session.add(BotUser(chat_id=chat_id, role=role))

    async def remove_user(self, chat_id: int) -> None:
        """Удаляет пользователя по chat_id."""
        await self.session.execute(delete(BotUser).where(BotUser.chat_id == chat_id))

    async def list_users(self) -> list[dict[str, Any]]:
        """Возвращает список пользователей, отсортированный по дате создания."""
        res = await self.session.execute(
            select(BotUser).order_by(BotUser.created_at.desc())
        )
        objs = res.scalars().all()
        return [
            {
                "id": o.id,
                "chat_id": o.chat_id,
                "role": o.role,
                "created_at": o.created_at,
            }
            for o in objs
        ]
