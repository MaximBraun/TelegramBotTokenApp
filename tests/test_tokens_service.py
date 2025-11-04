"""Основные тесты для TokensService"""

from unittest.mock import AsyncMock

import pytest

from app.services.tokens_service import TokensService


class TestTokensService:
    """Тесты для TokensService"""

    @pytest.fixture
    def mock_user_data_repo(self):
        return AsyncMock()

    @pytest.fixture
    def mock_logs_repo(self):
        return AsyncMock()

    @pytest.fixture
    def service(self, mock_user_data_repo, mock_logs_repo) -> TokensService:
        """Создает экземпляр TokensService"""
        return TokensService(
            mysql_user_data_repo=mock_user_data_repo,
            sqlite_logs_repo=mock_logs_repo,
        )

    async def test_issue_tokens_success(
        self, service: TokensService, mock_user_data_repo, mock_logs_repo
    ):
        """Тест: успешная выдача токенов"""
        mock_user_data_repo.increment_if_exists.return_value = True

        result = await service.issue_tokens(
            user_id="user1", app_id="app1", amount=100, performed_by_chat_id=123
        )

        assert result is True
        mock_user_data_repo.increment_if_exists.assert_awaited_once_with(
            "user1", "app1", 100
        )
        mock_logs_repo.log_issue.assert_awaited_once()

    async def test_issue_tokens_invalid_amount(self, service: TokensService):
        """Тест: невалидная сумма"""
        result = await service.issue_tokens(
            user_id="user1", app_id="app1", amount=0, performed_by_chat_id=123
        )
        assert result is False

    async def test_get_balance(self, service: TokensService, mock_user_data_repo):
        """Тест: получение баланса"""
        mock_user_data_repo.get_balance.return_value = 150

        result = await service.get_balance("user1", "app1")

        assert result == 150

