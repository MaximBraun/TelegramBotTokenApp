# Docker Setup для Telegram Bot Token

## Требования

- Docker Engine 20.10+
- Docker Compose 2.0+
- MySQL сервер, установленный на хосте (не в контейнере)

## Быстрый старт

1. **Убедитесь, что MySQL установлен и запущен на сервере:**
   ```bash
   # Проверка статуса MySQL
   sudo systemctl status mysql
   # или
   sudo systemctl status mariadb
   ```

2. **Создайте базу данных и пользователя в MySQL:**
   ```sql
   CREATE DATABASE telegram_bot;
   CREATE USER 'bot_user'@'localhost' IDENTIFIED BY 'bot_password';
   GRANT ALL PRIVILEGES ON telegram_bot.* TO 'bot_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

3. **Скопируйте пример файла окружения:**
   ```bash
   cp env.example .env
   ```

4. **Отредактируйте `.env` файл и укажите:**
   - `BOT_TOKEN` - токен вашего Telegram бота
   - `ADMIN_CHAT_IDS` - список ID администраторов (через запятую)
   - `ALLOWED_CHAT_IDS` - список разрешённых пользователей (через запятую)
   - Настройки подключения к MySQL (хост, порт, пользователь, пароль, база данных)

5. **Запустите приложение:**
   ```bash
   docker compose up -d
   ```

6. **Проверьте логи:**
   ```bash
   docker compose logs -f bot
   ```

## Структура сервисов

- **bot** - основное приложение Telegram бота

Примечание: MySQL должен быть установлен отдельно на сервере, контейнер подключается к нему через `network_mode: host`.

## Переменные окружения

### Обязательные
- `BOT_TOKEN` - токен Telegram бота

### Настройки MySQL (подключение к внешнему серверу)
- `MYSQL_HOST` - хост MySQL (по умолчанию: `localhost`)
- `MYSQL_PORT` - порт MySQL (по умолчанию: `3306`)
- `MYSQL_USER` - пользователь MySQL (по умолчанию: `bot_user`)
- `MYSQL_PASSWORD` - пароль MySQL (по умолчанию: `bot_password`)
- `MYSQL_DB` - имя базы данных (по умолчанию: `telegram_bot`)
- `MYSQL_POOL_SIZE` - размер пула соединений (по умолчанию: `10`)

### Другие настройки
- `SQLITE_BOT_DB_PATH` - путь к SQLite файлу (по умолчанию: `/app/data/bot.db`)
- `ADMIN_CHAT_IDS` - список ID администраторов через запятую
- `ALLOWED_CHAT_IDS` - список разрешённых пользователей через запятую

## Команды

### Запуск
```bash
docker compose up -d
```

### Остановка
```bash
docker compose down
```

### Просмотр логов
```bash
docker compose logs -f bot
```

### Пересборка образа
```bash
docker compose build --no-cache
docker compose up -d
```

### Выполнение миграций (если нужно)
```bash
docker compose exec bot alembic upgrade head
```

## Volumes

Данные сохраняются в именованных volumes:
- `bot_data` - SQLite база данных бота

## Сеть

Контейнер использует `network_mode: host` для прямого доступа к MySQL на хосте.

## Troubleshooting

### Бот не запускается
1. Проверьте логи: `docker-compose logs bot`
2. Убедитесь, что `BOT_TOKEN` правильно указан в `.env`
3. Проверьте, что MySQL запущен на хосте: `sudo systemctl status mysql`

### Проблемы с подключением к MySQL
1. Убедитесь, что MySQL запущен на сервере
2. Проверьте, что пользователь и база данных созданы
3. Проверьте переменные окружения для MySQL в `.env`
4. Убедитесь, что MySQL принимает подключения с localhost:
   ```sql
   SELECT user, host FROM mysql.user WHERE user = 'bot_user';
   ```
5. Если MySQL слушает только на 127.0.0.1, убедитесь, что используется `MYSQL_HOST=localhost` или `MYSQL_HOST=127.0.0.1`

### Очистка данных
```bash
# Остановить и удалить контейнеры и volumes
docker compose down -v
```

Примечание: Данные MySQL не удаляются, так как они хранятся на хосте, а не в Docker volume.

