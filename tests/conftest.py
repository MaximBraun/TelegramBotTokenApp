"""Pytest configuration and shared fixtures"""

from typing import AsyncGenerator

import pytest
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.models.base import Base


@pytest.fixture
async def sqlite_engine() -> AsyncGenerator[AsyncEngine, None]:
    """Создает тестовую SQLite базу данных в памяти"""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
        future=True,
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    await engine.dispose()


@pytest.fixture
async def sqlite_session(
    sqlite_engine: AsyncEngine,
) -> AsyncGenerator[AsyncSession, None]:
    """Создает сессию SQLite для тестов"""
    async_session_maker = async_sessionmaker(
        bind=sqlite_engine,
        expire_on_commit=False,
        class_=AsyncSession,
    )
    
    async with async_session_maker() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def sqlite_sessionmaker(
    sqlite_engine: AsyncEngine,
) -> async_sessionmaker[AsyncSession]:
    """Создает sessionmaker для SQLite"""
    return async_sessionmaker(
        bind=sqlite_engine,
        expire_on_commit=False,
        class_=AsyncSession,
    )


@pytest.fixture
def admin_chat_ids() -> list[int]:
    """ID администраторов для тестов"""
    return [123456789]


@pytest.fixture
def allowed_chat_ids() -> list[int]:
    """ID разрешенных пользователей для тестов"""
    return [123456789, 987654321]

