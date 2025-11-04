from typing import Any, Protocol


class ApplicationsRepo(Protocol):
    """Протокол для работы с приложениями"""

    async def list_applications(
        self, limit: int | None = None, offset: int = 0
    ) -> list[dict[str, Any]]: ...
    async def get_by_application_id(
        self, application_id: str, for_update: bool = False
    ) -> dict[str, Any] | None: ...
    async def update_available_tokens(
        self, application_id: str, new_value: int
    ) -> int: ...


class UserDataRepo(Protocol):
    """Протокол для работы с пользовательскими данными"""

    async def get_user_app(
        self, user_id: str, app_id: str, for_update: bool = False
    ) -> dict[str, Any] | None: ...
    async def increment_if_exists(
        self, user_id: str, app_id: str, delta: int
    ) -> bool: ...
    async def get_balance(self, user_id: str, app_id: str) -> int | None: ...
    async def create_user(self, user_id: str, app_id: str, balance: int) -> bool: ...


class AuthRepo(Protocol):
    """Протокол для работы с авторизацией пользователей"""

    async def get_user(self, chat_id: int) -> dict[str, Any] | None: ...
    async def add_user(self, chat_id: int, role: str) -> None: ...
    async def remove_user(self, chat_id: int) -> None: ...
    async def list_users(self) -> list[dict[str, Any]]: ...


class LogsRepo(Protocol):
    """Протокол для работы с логами"""

    async def add_token_toggle(
        self,
        application_id: str,
        prev_value: int | None,
        new_value: int,
        action: str,
        performed_by_chat_id: int,
    ) -> None: ...
    async def log_issue(
        self, user_id: str, app_id: str, amount: int, performed_by_chat_id: int
    ) -> None: ...


class TokensBackupRepo(Protocol):
    """Протокол для работы с резервными копиями токенов"""

    async def get_previous(self, application_id: str) -> dict[str, Any] | None: ...
    async def set_previous(self, application_id: str, value: int) -> None: ...
