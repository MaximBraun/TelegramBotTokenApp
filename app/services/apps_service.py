from typing import Any

from app.ports.repositories import ApplicationsRepo, LogsRepo, TokensBackupRepo


class AppsService:
    """Сервис для работы с приложениями и управлением токенами"""

    def __init__(
        self,
        mysql_apps_repo: ApplicationsRepo,
        sqlite_logs_repo: LogsRepo,
        sqlite_backup_repo: TokensBackupRepo,
    ) -> None:
        self.mysql_apps_repo = mysql_apps_repo
        self.sqlite_logs_repo = sqlite_logs_repo
        self.sqlite_backup_repo = sqlite_backup_repo

    async def list_applications(
        self, limit: int | None = None, offset: int = 0
    ) -> list[dict[str, Any]]:
        """Получает список приложений"""
        return await self.mysql_apps_repo.list_applications(limit, offset)

    async def disable_tokens(
        self, application_id: str, performed_by_chat_id: int
    ) -> bool:
        """Отключает токены приложения"""
        app = await self.mysql_apps_repo.get_by_application_id(
            application_id, for_update=True
        )
        if not app:
            return False

        current_value = app["available_tokens"]
        if current_value == 0:
            return False

        # Сохраняем предыдущее значение в бэкап
        await self.sqlite_backup_repo.set_previous(application_id, current_value)

        # Отключаем токены
        await self.mysql_apps_repo.update_available_tokens(application_id, 0)

        # Логируем действие
        await self.sqlite_logs_repo.add_token_toggle(
            application_id=application_id,
            prev_value=current_value,
            new_value=0,
            action="disable",
            performed_by_chat_id=performed_by_chat_id,
        )
        return True

    async def enable_tokens_restore(
        self, application_id: str, performed_by_chat_id: int
    ) -> tuple[bool, str]:
        """Восстанавливает предыдущее значение токенов"""
        backup = await self.sqlite_backup_repo.get_previous(application_id)
        if not backup:
            return False, "Предыдущее значение не найдено"

        prev_value = backup["previous_value"]
        await self.mysql_apps_repo.update_available_tokens(application_id, prev_value)

        await self.sqlite_logs_repo.add_token_toggle(
            application_id=application_id,
            prev_value=0,
            new_value=prev_value,
            action="enable",
            performed_by_chat_id=performed_by_chat_id,
        )
        return True, f"Восстановлено значение {prev_value}"

    async def enable_tokens_manual(
        self, application_id: str, value: int, performed_by_chat_id: int
    ) -> bool:
        """Устанавливает токены вручную"""
        app = await self.mysql_apps_repo.get_by_application_id(
            application_id, for_update=True
        )
        if not app:
            return False

        current_value = app["available_tokens"]
        await self.mysql_apps_repo.update_available_tokens(application_id, value)

        # Обновляем бэкап, если значение больше 0
        if value > 0:
            await self.sqlite_backup_repo.set_previous(application_id, value)

        await self.sqlite_logs_repo.add_token_toggle(
            application_id=application_id,
            prev_value=current_value,
            new_value=value,
            action="enable",
            performed_by_chat_id=performed_by_chat_id,
        )
        return True


class AppsServiceReadOnly:
    """Сервис только для чтения приложений (без логирования и бэкапов)"""

    def __init__(self, apps_repo: ApplicationsRepo) -> None:
        self.apps_repo = apps_repo

    async def list_applications(
        self, limit: int | None = None, offset: int = 0
    ) -> list[dict[str, Any]]:
        """Получает список приложений"""
        return await self.apps_repo.list_applications(limit, offset)

    async def get_by_application_id(
        self, application_id: str, for_update: bool = False
    ) -> dict[str, Any] | None:
        """Получает приложение по ID"""
        return await self.apps_repo.get_by_application_id(application_id, for_update)
