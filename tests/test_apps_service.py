"""Основные тесты для AppsService"""

from unittest.mock import AsyncMock

import pytest

from app.services.apps_service import AppsService, AppsServiceReadOnly


class TestAppsServiceReadOnly:
    """Тесты для AppsServiceReadOnly"""

    @pytest.fixture
    def mock_apps_repo(self):
        """Mock репозиторий приложений"""
        return AsyncMock()

    @pytest.fixture
    def service(self, mock_apps_repo) -> AppsServiceReadOnly:
        """Создает экземпляр AppsServiceReadOnly"""
        return AppsServiceReadOnly(apps_repo=mock_apps_repo)

    async def test_list_applications(self, service: AppsServiceReadOnly, mock_apps_repo):
        """Тест: получение списка приложений"""
        mock_apps = [
            {"id": 1, "name": "App1", "application_id": "app1", "available_tokens": 10}
        ]
        mock_apps_repo.list_applications.return_value = mock_apps

        result = await service.list_applications()
        assert result == mock_apps
        mock_apps_repo.list_applications.assert_awaited_once()


class TestAppsService:
    """Тесты для AppsService"""

    @pytest.fixture
    def mock_apps_repo(self):
        return AsyncMock()

    @pytest.fixture
    def mock_logs_repo(self):
        return AsyncMock()

    @pytest.fixture
    def mock_backup_repo(self):
        return AsyncMock()

    @pytest.fixture
    def service(self, mock_apps_repo, mock_logs_repo, mock_backup_repo) -> AppsService:
        """Создает экземпляр AppsService"""
        return AppsService(
            mysql_apps_repo=mock_apps_repo,
            sqlite_logs_repo=mock_logs_repo,
            sqlite_backup_repo=mock_backup_repo,
        )

    async def test_disable_tokens_success(
        self, service: AppsService, mock_apps_repo, mock_logs_repo, mock_backup_repo
    ):
        """Тест: успешное отключение токенов"""
        mock_app = {
            "id": 1,
            "name": "App1",
            "application_id": "app1",
            "available_tokens": 10,
        }
        mock_apps_repo.get_by_application_id.return_value = mock_app
        mock_apps_repo.update_available_tokens.return_value = 1

        result = await service.disable_tokens("app1", performed_by_chat_id=123)

        assert result is True
        mock_backup_repo.set_previous.assert_awaited_once_with("app1", 10)
        mock_apps_repo.update_available_tokens.assert_awaited_once_with("app1", 0)

    async def test_enable_tokens_restore_success(
        self, service: AppsService, mock_apps_repo, mock_logs_repo, mock_backup_repo
    ):
        """Тест: успешное восстановление токенов"""
        mock_backup = {"application_id": "app1", "previous_value": 15}
        mock_backup_repo.get_previous.return_value = mock_backup

        success, message = await service.enable_tokens_restore(
            "app1", performed_by_chat_id=123
        )

        assert success is True
        assert "Восстановлено значение 15" in message

