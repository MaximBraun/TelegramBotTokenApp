from typing import Any

from app.ports.repositories import AuthRepo


class AuthService:
    """Сервис для работы с авторизацией пользователей"""

    def __init__(
        self,
        auth_repo: AuthRepo,
        admin_chat_ids: list[int],
        allowed_chat_ids: list[int],
    ) -> None:
        self.auth_repo = auth_repo
        self.admin_chat_ids = admin_chat_ids
        self.allowed_chat_ids = allowed_chat_ids

    async def is_allowed(self, chat_id: int) -> bool:
        """Проверяет, разрешен ли доступ пользователю"""
        if chat_id in self.admin_chat_ids:
            return True
        if chat_id in self.allowed_chat_ids:
            return True

        user = await self.auth_repo.get_user(chat_id)
        return user is not None

    async def is_admin(self, chat_id: int) -> bool:
        """Проверяет, является ли пользователь администратором"""
        if chat_id in self.admin_chat_ids:
            return True
        user = await self.auth_repo.get_user(chat_id)
        return user is not None and user.get("role") == "admin"

    async def add_user(self, chat_id: int, role: str) -> None:
        """Добавляет нового пользователя"""
        await self.auth_repo.add_user(chat_id, role)

    async def remove_user(self, chat_id: int) -> None:
        """Удаляет пользователя"""
        await self.auth_repo.remove_user(chat_id)

    async def list_users(self) -> list[dict[str, Any]]:
        """Возвращает список всех пользователей"""
        return await self.auth_repo.list_users()
