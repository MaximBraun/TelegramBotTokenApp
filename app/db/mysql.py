from contextlib import asynccontextmanager

import aiomysql

MYSQL_POOL: aiomysql.Pool | None = None


async def init_mysql_pool(
    host: str, port: int, user: str, password: str, db: str, maxsize: int = 10
) -> aiomysql.Pool:
    global MYSQL_POOL
    MYSQL_POOL = await aiomysql.create_pool(
        host=host,
        port=port,
        user=user,
        password=password,
        db=db,
        minsize=1,
        maxsize=maxsize,
        autocommit=False,
        charset="utf8mb4",
        cursorclass=aiomysql.DictCursor,
    )
    return MYSQL_POOL


async def close_mysql_pool():
    global MYSQL_POOL
    if MYSQL_POOL:
        MYSQL_POOL.close()
        await MYSQL_POOL.wait_closed()
        MYSQL_POOL = None


@asynccontextmanager
async def mysql_conn_cursor(dict_cursor: bool = True):
    if not MYSQL_POOL:
        raise RuntimeError("MySQL pool not initialized")
    async with MYSQL_POOL.acquire() as conn:
        async with conn.cursor(
            aiomysql.DictCursor if dict_cursor else aiomysql.Cursor
        ) as cursor:
            try:
                yield conn, cursor
                await conn.commit()
            except Exception:
                await conn.rollback()
                raise
