import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from app.bot.middlewares.auth import AuthMiddleware
from app.bot.routers import setup_routers
from app.config.settings import get_settings
from app.db.mysql import close_mysql_pool, init_mysql_pool
from app.db.sqlite import create_sqlite_engine, create_sqlite_sessionmaker
from app.startup.seed import seed_allowed_users

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def setup_bot_commands(bot: Bot) -> None:
    commands = [
        BotCommand(command="start", description="Запуск и меню"),
        BotCommand(command="info", description="Информация о командах и кнопках"),
        BotCommand(command="apps", description="Список приложений"),
        BotCommand(command="search", description="Поиск приложения по ID"),
        BotCommand(command="issue", description="Выдать токены"),
        BotCommand(command="balance", description="Показать баланс user_id/app_id"),
        BotCommand(command="admin", description="Админ-меню"),
    ]
    await bot.set_my_commands(commands)


async def main():
    """Главная функция запуска бота"""
    settings = get_settings()

    logger.info("Инициализация базы данных...")

    # Инициализация MySQL
    await init_mysql_pool(
        settings.mysql_host,
        settings.mysql_port,
        settings.mysql_user,
        settings.mysql_password,
        settings.mysql_db,
        settings.mysql_pool_size,
    )
    logger.info("MySQL pool инициализирован")

    # Инициализация SQLite
    sqlite_engine = create_sqlite_engine(settings.sqlite_bot_url)
    sqlite_sm = create_sqlite_sessionmaker(sqlite_engine)
    await seed_allowed_users(sqlite_sm)
    logger.info("SQLite схема инициализирована")

    # Создание бота и диспетчера
    bot = Bot(token=settings.bot_token)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Меню команд в клиенте Telegram
    await setup_bot_commands(bot)

    # Настройка middleware для авторизации
    security = settings.security
    auth_middleware = AuthMiddleware(
        sqlite_sm,
        admin_chat_ids=security.admin_chat_ids,
        allowed_chat_ids=security.allowed_chat_ids,
    )
    dp.message.middleware(auth_middleware)
    dp.callback_query.middleware(auth_middleware)
    logger.info("Auth middleware подключен")

    # Настройка роутеров
    main_router = setup_routers(
        sqlite_sm,
        admin_chat_ids=security.admin_chat_ids,
        allowed_chat_ids=security.allowed_chat_ids,
    )
    dp.include_router(main_router)
    logger.info("Роутеры настроены")

    # Запуск polling
    logger.info("Запуск бота...")
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await close_mysql_pool()
        await sqlite_engine.dispose()
        await bot.session.close()
        logger.info("Бот остановлен")


if __name__ == "__main__":
    asyncio.run(main())
