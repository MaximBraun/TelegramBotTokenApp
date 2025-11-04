"""Фабрики для создания сервисов с зависимостями"""

from app.ports.repositories import (
    ApplicationsRepo,
    AuthRepo,
    LogsRepo,
    TokensBackupRepo,
    UserDataRepo,
)
from app.services.apps_service import AppsService, AppsServiceReadOnly
from app.services.auth_service import AuthService
from app.services.tokens_service import TokensService


class ServiceFactory:
    """Фабрика для создания сервисов с корректными зависимостями"""

    @staticmethod
    def create_apps_service(
        apps_repo: ApplicationsRepo,
        logs_repo: LogsRepo,
        backup_repo: TokensBackupRepo,
    ) -> AppsService:
        """Создает полный сервис для работы с приложениями (с логированием и бэкапами)"""
        return AppsService(
            mysql_apps_repo=apps_repo,
            sqlite_logs_repo=logs_repo,
            sqlite_backup_repo=backup_repo,
        )

    @staticmethod
    def create_apps_service_readonly(
        apps_repo: ApplicationsRepo,
    ) -> AppsServiceReadOnly:
        """Создает сервис только для чтения (без логирования и бэкапов)"""
        return AppsServiceReadOnly(apps_repo=apps_repo)

    @staticmethod
    def create_tokens_service(
        user_data_repo: UserDataRepo,
        logs_repo: LogsRepo | None = None,
    ) -> TokensService:
        """Создает сервис для работы с токенами"""
        return TokensService(
            mysql_user_data_repo=user_data_repo,
            sqlite_logs_repo=logs_repo,
        )

    @staticmethod
    def create_auth_service(
        auth_repo: AuthRepo,
        admin_chat_ids: list[int],
        allowed_chat_ids: list[int],
    ) -> AuthService:
        """Создает сервис для работы с авторизацией"""
        return AuthService(
            auth_repo=auth_repo,
            admin_chat_ids=admin_chat_ids,
            allowed_chat_ids=allowed_chat_ids,
        )
