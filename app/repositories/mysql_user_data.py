from typing import Any


class MySQLUserDataRepository:
    """Репозиторий работы с таблицей user_data в MySQL."""
    def __init__(self, cursor) -> None:
        self.cur = cursor

    async def get_user_app(
        self, user_id: str, app_id: str, for_update: bool = False
    ) -> dict[str, Any] | None:
        """Возвращает запись пользователя по паре (user_id, app_id).

        Args:
            user_id: Идентификатор пользователя.
            app_id: Идентификатор приложения.
            for_update: Блокировать строку FOR UPDATE.
        """
        sql = """
            SELECT id, user_id, app_id, balance, app_id_usage, created_at
            FROM user_data
            WHERE user_id = %s AND app_id = %s
        """
        if for_update:
            sql += " FOR UPDATE"
        await self.cur.execute(sql, (user_id, app_id))
        return await self.cur.fetchone()  # type: ignore[no-any-return]

    async def increment_if_exists(self, user_id: str, app_id: str, delta: int) -> bool:
        """Увеличивает баланс, если запись существует."""
        sql = """
            UPDATE user_data
            SET balance = balance + %s
            WHERE user_id = %s AND app_id = %s
        """
        await self.cur.execute(sql, (delta, user_id, app_id))
        return self.cur.rowcount > 0  # type: ignore[no-any-return]

    async def get_balance(self, user_id: str, app_id: str) -> int | None:
        """Возвращает баланс по паре (user_id, app_id) или None."""
        sql = """
            SELECT balance
            FROM user_data
            WHERE user_id = %s AND app_id = %s
        """
        await self.cur.execute(sql, (user_id, app_id))
        row = await self.cur.fetchone()
        return None if not row else row.get("balance")
    
    async def create_user(self, user_id: str, app_id: str, balance: int) -> bool:
        """Создаёт новую запись user_data с исходным балансом."""
        sql = """
            INSERT INTO user_data (user_id, app_id, balance) VALUES (%s, %s, %s)
        """
        await self.cur.execute(sql, (user_id, app_id, balance))
        return self.cur.rowcount > 0

