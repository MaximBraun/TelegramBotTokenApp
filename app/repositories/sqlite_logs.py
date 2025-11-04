from sqlalchemy.ext.asyncio import AsyncSession

from app.models.token_issue_log import TokenIssueLog
from app.models.token_toggle_log import TokenToggleLog


class SQLiteLogsRepository:
    """Репозиторий логов переключения и выдачи токенов в SQLite."""
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add_token_toggle(
        self,
        application_id: str,
        prev_value: int | None,
        new_value: int,
        action: str,
        performed_by_chat_id: int,
    ) -> None:
        """Добавляет запись лога изменения значения доступных токенов."""
        self.session.add(
            TokenToggleLog(
                application_id=application_id,
                prev_value=prev_value,
                new_value=new_value,
                action=action,
                performed_by_chat_id=performed_by_chat_id,
            )
        )

    async def log_issue(
        self, user_id: str, app_id: str, amount: int, performed_by_chat_id: int
    ) -> None:
        """Логирует выдачу токенов пользователю."""
        self.session.add(
            TokenIssueLog(
                user_id=user_id,
                app_id=app_id,
                amount=amount,
                performed_by_chat_id=performed_by_chat_id,
            )
        )
