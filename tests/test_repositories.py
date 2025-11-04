"""Основные тесты для репозиториев"""

import pytest

from app.repositories.sqlite_auth import SQLiteAuthRepository
from app.repositories.sqlite_logs import SQLiteLogsRepository
from app.repositories.sqlite_tokens_backup import SQLiteTokensBackupRepository


class TestSQLiteAuthRepository:
    """Тесты для SQLiteAuthRepository"""

    async def test_add_and_get_user(self, sqlite_session):
        """Тест: добавление и получение пользователя"""
        repo = SQLiteAuthRepository(sqlite_session)
        await repo.add_user(123456, "admin")
        await sqlite_session.commit()

        user = await repo.get_user(123456)
        assert user is not None
        assert user["chat_id"] == 123456
        assert user["role"] == "admin"

    async def test_remove_user(self, sqlite_session):
        """Тест: удаление пользователя"""
        repo = SQLiteAuthRepository(sqlite_session)
        await repo.add_user(123456, "admin")
        await sqlite_session.commit()

        await repo.remove_user(123456)
        await sqlite_session.commit()

        user = await repo.get_user(123456)
        assert user is None


class TestSQLiteLogsRepository:
    """Тесты для SQLiteLogsRepository"""

    async def test_add_token_toggle(self, sqlite_session):
        """Тест: добавление лога переключения токенов"""
        repo = SQLiteLogsRepository(sqlite_session)
        await repo.add_token_toggle(
            application_id="app1",
            prev_value=10,
            new_value=0,
            action="disable",
            performed_by_chat_id=123,
        )
        await sqlite_session.commit()

        from sqlalchemy import select
        from app.models.token_toggle_log import TokenToggleLog

        result = await sqlite_session.execute(
            select(TokenToggleLog).where(TokenToggleLog.application_id == "app1")
        )
        log = result.scalar_one_or_none()
        assert log is not None
        assert log.application_id == "app1"


class TestSQLiteTokensBackupRepository:
    """Тесты для SQLiteTokensBackupRepository"""

    async def test_set_and_get_previous(self, sqlite_session):
        """Тест: установка и получение бэкапа"""
        repo = SQLiteTokensBackupRepository(sqlite_session)
        await repo.set_previous("app1", 15)
        await sqlite_session.commit()

        backup = await repo.get_previous("app1")
        assert backup is not None
        assert backup["application_id"] == "app1"
        assert backup["previous_value"] == 15

