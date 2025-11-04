from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def create_sqlite_engine(sqlite_url: str) -> AsyncEngine:
    engine = create_async_engine(
        sqlite_url,
        future=True,
    )
    return engine


def create_sqlite_sessionmaker(engine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
        class_=AsyncSession,
    )
