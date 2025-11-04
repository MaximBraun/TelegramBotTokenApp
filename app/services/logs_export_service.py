"""Сервис для экспорта логов в CSV"""

import csv
import tempfile
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models.token_issue_log import TokenIssueLog
from app.models.token_toggle_log import TokenToggleLog


class LogsExportService:
    """Сервис для экспорта логов в CSV файлы"""

    def __init__(self, sqlite_sessionmaker: async_sessionmaker[AsyncSession]) -> None:
        self.sqlite_sm = sqlite_sessionmaker

    async def export_toggle_logs(self) -> str:
        """Экспортирует логи переключения токенов в CSV файл"""
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")

        with tempfile.NamedTemporaryFile(
            "w",
            suffix=f"_toggle_logs_{ts}.csv",
            delete=False,
            encoding="utf-8",
            newline="",
        ) as tmp_toggle:
            writer_t = csv.writer(tmp_toggle)
            writer_t.writerow(
                [
                    "id",
                    "created_at",
                    "performed_by_chat_id",
                    "application_id",
                    "prev_value",
                    "new_value",
                    "action",
                ]
            )
            async with self.sqlite_sm() as session:
                res_t = await session.execute(
                    select(TokenToggleLog).order_by(TokenToggleLog.id.desc())
                )
                for log in res_t.scalars().all():
                    writer_t.writerow(
                        [
                            log.id,
                            log.created_at,
                            log.performed_by_chat_id,
                            log.application_id,
                            log.prev_value,
                            log.new_value,
                            log.action,
                        ]
                    )
            return tmp_toggle.name

    async def export_issue_logs(self) -> str:
        """Экспортирует логи выдачи токенов в CSV файл"""
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")

        with tempfile.NamedTemporaryFile(
            "w",
            suffix=f"_issue_logs_{ts}.csv",
            delete=False,
            encoding="utf-8",
            newline="",
        ) as tmp_issue:
            writer_i = csv.writer(tmp_issue)
            writer_i.writerow(
                [
                    "id",
                    "created_at",
                    "performed_by_chat_id",
                    "user_id",
                    "app_id",
                    "amount",
                ]
            )
            async with self.sqlite_sm() as session:
                res_i = await session.execute(
                    select(TokenIssueLog).order_by(TokenIssueLog.id.desc())
                )
                for log in res_i.scalars().all():
                    writer_i.writerow(
                        [
                            log.id,
                            log.created_at,
                            log.performed_by_chat_id,
                            log.user_id,
                            log.app_id,
                            log.amount,
                        ]
                    )
            return tmp_issue.name
