"""Основные тесты для AuthService"""

from unittest.mock import AsyncMock

import pytest

from app.services.auth_service import AuthService


class TestAuthService:
    """Тесты для AuthService"""

    @pytest.fixture
    def mock_auth_repo(self):
        """Mock репозиторий для авторизации"""
        mock = AsyncMock()
        mock.get_user = AsyncMock(return_value=None)
        return mock

    @pytest.fixture
    def auth_service(
        self, mock_auth_repo, admin_chat_ids, allowed_chat_ids
    ) -> AuthService:
        """Создает экземпляр AuthService для тестов"""
        return AuthService(
            auth_repo=mock_auth_repo,
            admin_chat_ids=admin_chat_ids,
            allowed_chat_ids=allowed_chat_ids,
        )

    async def test_is_allowed_admin(self, auth_service: AuthService, admin_chat_ids):
        """Тест: админ должен иметь доступ"""
        result = await auth_service.is_allowed(admin_chat_ids[0])
        assert result is True

    async def test_is_allowed_user_in_db(self, auth_service: AuthService, mock_auth_repo):
        """Тест: пользователь из БД должен иметь доступ"""
        mock_auth_repo.get_user.return_value = {"chat_id": 999, "role": "user"}
        result = await auth_service.is_allowed(999)
        assert result is True

    async def test_is_admin(self, auth_service: AuthService, admin_chat_ids):
        """Тест: проверка админа"""
        result = await auth_service.is_admin(admin_chat_ids[0])
        assert result is True

    async def test_is_admin_user_role(self, auth_service: AuthService, mock_auth_repo):
        """Тест: пользователь с ролью admin"""
        mock_auth_repo.get_user.return_value = {"chat_id": 999, "role": "admin"}
        result = await auth_service.is_admin(999)
        assert result is True

    async def test_add_user(self, auth_service: AuthService, mock_auth_repo):
        """Тест: добавление пользователя"""
        await auth_service.add_user(123, "admin")
        mock_auth_repo.add_user.assert_awaited_once_with(123, "admin")

