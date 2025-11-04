from app.ports.repositories import LogsRepo, UserDataRepo


class TokensService:
    """Сервис для работы с токенами пользователей"""

    def __init__(
        self,
        mysql_user_data_repo: UserDataRepo,
        sqlite_logs_repo: LogsRepo | None,
    ) -> None:
        self.mysql_user_data_repo = mysql_user_data_repo
        self.sqlite_logs_repo = sqlite_logs_repo

    async def issue_tokens(
        self, user_id: str, app_id: str, amount: int, performed_by_chat_id: int
    ) -> bool:
        """Выдает токены пользователю"""
        if amount <= 0:
            return False

        updated = await self.mysql_user_data_repo.increment_if_exists(
            user_id, app_id, amount
        )
        if not updated:
            return False

        if self.sqlite_logs_repo is not None:
            await self.sqlite_logs_repo.log_issue(
                user_id=user_id,
                app_id=app_id,
                amount=amount,
                performed_by_chat_id=performed_by_chat_id,
            )
        return True

    async def get_balance(self, user_id: str, app_id: str) -> int | None:
        """Получает баланс токенов пользователя"""
        return await self.mysql_user_data_repo.get_balance(user_id, app_id)
