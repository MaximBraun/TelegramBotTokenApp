from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.app_token_backup import AppTokenBackup


class SQLiteTokensBackupRepository:
    """Репозиторий бэкапа предыдущих значений токенов приложений (SQLite)."""
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_previous(self, application_id: str) -> dict[str, Any] | None:
        """Возвращает предыдущие значения по application_id или None."""
        res = await self.session.execute(
            select(AppTokenBackup).where(
                AppTokenBackup.application_id == application_id
            )
        )
        obj = res.scalar_one_or_none()

        return (
            {
                "application_id": obj.application_id,
                "previous_value": obj.previous_value,
                "updated_at": obj.updated_at,
            }
            if obj
            else None
        )

    async def set_previous(self, application_id: str, value: int) -> None:
        """Создаёт/обновляет запись бэкапа для application_id."""
        res = await self.session.execute(
            select(AppTokenBackup).where(
                AppTokenBackup.application_id == application_id
            )
        )
        obj = res.scalar_one_or_none()

        if obj:
            obj.previous_value = value
        else:
            self.session.add(
                AppTokenBackup(application_id=application_id, previous_value=value)
            )
