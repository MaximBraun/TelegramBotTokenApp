from typing import Any


class MySQLApplicationsRepository:
    """Репозиторий чтения/изменения приложений в MySQL."""
    def __init__(self, cursor) -> None:
        self.cur = cursor

    async def list_applications(
        self, limit: int | None = None, offset: int = 0
    ) -> list[dict[str, Any]]:
        """Возвращает список приложений с пагинацией."""
        base_sql = """
            SELECT id, name, application_id, available_tokens
            FROM applications
            ORDER BY id DESC
            """
        params: tuple[Any, ...] = ()
        if limit is not None:
            sql = base_sql + "\nLIMIT %s OFFSET %s"
            params = (limit, offset)
        else:
            sql = base_sql
        await self.cur.execute(sql, params)
        return await self.cur.fetchall() or []

    async def get_by_application_id(
        self, application_id: str, for_update: bool = False
    ) -> dict[str, Any] | None:
        """Возвращает приложение по application_id (опционально FOR UPDATE)."""
        sql = """
            SELECT id, name, application_id, available_tokens
            FROM applications
            WHERE application_id = %s
        """
        if for_update:
            sql += " FOR UPDATE"
        await self.cur.execute(sql, (application_id,))
        return await self.cur.fetchone()  # type: ignore[no-any-return]

    async def update_available_tokens(self, application_id: str, new_value: int) -> int:
        """Обновляет значение доступных токенов и возвращает число затронутых строк."""
        sql = """
            UPDATE applications
            SET available_tokens = %s
            WHERE application_id = %s
        """
        await self.cur.execute(sql, (new_value, application_id))
        return self.cur.rowcount  # type: ignore[no-any-return]
