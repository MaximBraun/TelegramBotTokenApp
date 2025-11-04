# Callback data keys and prefixes
class CALLBACK:
    APPS_LIST = "apps:list"
    APP_VIEW_PREFIX = "app:view:"
    APP_DISABLE_PREFIX = "app:disable:"
    APP_ENABLE_MENU_PREFIX = "app:enable_menu:"
    APP_ENABLE_RESTORE_PREFIX = "app:enable:restore:"
    APP_ENABLE_MANUAL_PREFIX = "app:enable:manual:"

    ADMIN_ADD_USER = "admin:add_user"
    ADMIN_REMOVE_USER = "admin:remove_user"
    ADMIN_LIST_USERS = "admin:list_users"
    ADMIN_LOGS = "admin:logs"


# Reusable UI texts
class TEXTS:
    NO_ACCESS = "❌ У вас нет прав для этой команды."
    NO_APPS = "📭 Приложений не найдено."
    APP_NOT_FOUND = "❌ Приложение не найдено."
    LIST_UPTODATE = "Список актуален"
    SEARCH_ENTER_APP_ID = "🔍 Введите <b>application_id</b> приложения для поиска:"
    SEARCH_APP_ID_EMPTY = "❌ application_id не может быть пустым. Попробуйте ещё раз:"

    # Start command
    START_WELCOME = (
        "👋 <b>Добро пожаловать в бота управления токенами!</b>\n\n"
        "<b>Доступные команды:</b>\n"
        "• /apps - Управление приложениями\n"
        "• /search [application_id] - Поиск приложения\n"
        "• /issue - Выдача токенов пользователям\n"
        "• /balance [user_id] [app_id] - Проверка баланса токенов\n"
        "• /info - Информация о командах и кнопках\n\n"
        "Используйте кнопки меню для навигации."
    )

    # Info command
    INFO_TEXT = (
        "ℹ️ <b>Информация о боте</b>\n\n"
        "📋 <b>Основные команды:</b>\n"
        "• <code>/start</code> - Запустить бота и показать главное меню\n"
        "• <code>/apps</code> - Показать список всех приложений\n"
        "• <code>/search [application_id]</code> - Найти приложение по ID\n"
        "• <code>/issue</code> - Выдать токены пользователю\n"
        "• <code>/balance [user_id] [app_id]</code> - Проверить баланс токенов\n"
        "• <code>/info</code> - Показать эту информацию\n"
        "• <code>/admin</code> - Административные функции (только для админов)\n\n"
        "🔘 <b>Кнопки главного меню:</b>\n"
        "• <code>📱 Приложения</code> - Открыть список приложений\n"
        "• <code>💎 Выдать токены</code> - Начать процесс выдачи токенов\n"
        "• <code>👥 Создать пользователя</code> - Создать запись пользователя в MySQL `user_data`\n\n"
        "⚙️ <b>Админ-команды:</b>\n"
        "• <code>/admin</code> - Открыть админ-панель\n"
        "• <code>/add_user &lt;chat_id&gt; &lt;role&gt;</code> - Добавить пользователя\n"
        "• <code>/remove_user &lt;chat_id&gt;</code> - Удалить пользователя\n"
        "• <code>/list_users</code> - Показать список пользователей\n\n"
        "📱 <b>Управление приложениями:</b>\n"
        "В списке приложений вы можете:\n"
        "• Просмотреть информацию о приложении\n"
        "• Включить/отключить токены\n"
        "• Восстановить предыдущее значение токенов\n"
        "• Установить новое значение токенов вручную\n\n"
        "💡 <b>Подсказка:</b> Используйте кнопки меню для быстрого доступа к функциям."
    )

    # Apps list
    APPS_LIST_HEADER = "{emoji} <b>Список приложений</b> ({count})\n\n"

    # App details
    APP_DETAILS_HEADER = "{emoji} <b>{name}</b>\n\n"
    APP_DETAILS_APP_ID = "<b>Application ID:</b> <code>{app_id}</code>\n"
    APP_DETAILS_TOKENS = "<b>Токены:</b> {count} {status}"
    APP_TOKENS_ENABLED = "✅ (включены)"
    APP_TOKENS_DISABLED = "❌ (отключены)"
    APP_ENABLE_CHOOSE = "Выберите способ включения токенов:"

    # Issue tokens
    ISSUE_TOKENS_START = (
        "💎 <b>Выдача токенов</b>\n\nВведите <b>user_id</b> пользователя:"
    )
    ISSUE_USER_ID_EMPTY = "❌ user_id не может быть пустым. Попробуйте ещё раз:"
    ISSUE_USER_ID_CONFIRMED = (
        "✅ User ID: <code>{user_id}</code>\n\nВведите <b>app_id</b> приложения:"
    )
    ISSUE_APP_ID_EMPTY = "❌ app_id не может быть пустым. Попробуйте ещё раз:"
    ISSUE_APP_ID_CONFIRMED = "✅ App ID: <code>{app_id}</code>\n\nВведите <b>сумму токенов</b> (целое число > 0):"
    ISSUE_AMOUNT_INVALID = "❌ Сумма должна быть больше 0. Попробуйте ещё раз:"
    ISSUE_AMOUNT_NOT_INT = "❌ Введите целое число. Попробуйте ещё раз:"
    ISSUE_SUCCESS = (
        "✅ <b>Токены успешно выданы!</b>\n\n"
        "<b>User ID:</b> <code>{user_id}</code>\n"
        "<b>App ID:</b> <code>{app_id}</code>\n"
        "<b>Выдано:</b> <code>{amount}</code> токенов"
    )
    ISSUE_NOT_FOUND = "❌ Запись user_id + app_id не найдена. Токены не выданы."

    # Balance
    BALANCE_START = "🏦 <b>Проверка баланса</b>\n\nВведите <b>user_id</b>:"
    BALANCE_WRONG_FORMAT = (
        "❌ Неверный формат команды. Используйте: /balance user_id app_id"
    )
    BALANCE_USER_ID_EMPTY = "❌ user_id не может быть пустым. Попробуйте ещё раз:"
    BALANCE_USER_ID_CONFIRMED = (
        "✅ User ID: <code>{user_id}</code>\n\nВведите <b>app_id</b>:"
    )
    BALANCE_APP_ID_EMPTY = "❌ app_id не может быть пустым. Попробуйте ещё раз:"
    BALANCE_NOT_FOUND = "❌ Запись user_id + app_id не найдена."
    BALANCE_RESULT = "🏦 <b>Баланс</b>\n\n<code>{user_id}</code> / <code>{app_id}</code>\n<b>Токены:</b> <code>{balance}</code>"

    # Create user_data entry (only via menu button)
    CREATE_USER_START = "👥 <b>Создание пользователя</b>\n\nВведите <b>user_id</b>:"
    CREATE_USER_USER_ID_EMPTY = "❌ user_id не может быть пустым. Попробуйте ещё раз:"
    CREATE_USER_USER_ID_CONFIRMED = (
        "✅ User ID: <code>{user_id}</code>\n\nВведите <b>app_id</b>:"
    )
    CREATE_USER_APP_ID_EMPTY = "❌ app_id не может быть пустым. Попробуйте ещё раз:"
    CREATE_USER_SUCCESS = (
        "✅ <b>Пользователь создан</b>\n\n<code>{user_id}</code> / <code>{app_id}</code>"
    )
    CREATE_USER_ALREADY_EXISTS = (
        "ℹ️ Запись уже существует для пары user_id + app_id."
    )
    CREATE_USER_ERROR = "❌ Ошибка при создании пользователя"

    # Enable tokens manual
    ENABLE_MANUAL_PROMPT = (
        "✏️ Введите новое значение токенов (целое число больше 0 и меньше {max_value}):"
    )
    ENABLE_MANUAL_INVALID = (
        "❌ Значение должно быть больше 0 и меньше {max_value}. Попробуйте ещё раз:"
    )
    ENABLE_MANUAL_NOT_INT = "❌ Введите целое число. Попробуйте ещё раз:"
    ENABLE_MANUAL_SUCCESS = "✅ Токены установлены: {value}"
    ENABLE_MANUAL_ERROR = "❌ Ошибка при установке токенов"

    # App actions
    APP_DISABLE_SUCCESS = "✅ Токены отключены"
    APP_DISABLE_ERROR = "❌ Ошибка при отключении"

    # Admin
    ADMIN_MENU = (
        "🛠 <b>Админ-меню</b>\n\nВыберите команду или используйте команды вручную:"
    )
    ADMIN_NO_ACCESS = "Нет доступа"
    ADMIN_ADD_USER_INFO = (
        "➕ <b>Добавить пользователя</b>\n\n"
        "Формат: <code>/add_user &lt;chat_id&gt; &lt;role&gt;</code>\n"
        "Роли: <code>admin</code> или <code>user</code>\n\n"
        "Пример: <code>/add_user 123456789 user</code>"
    )
    ADMIN_REMOVE_USER_INFO = (
        "➖ <b>Удалить пользователя</b>\n\n"
        "Формат: <code>/remove_user &lt;chat_id&gt;</code>\n\n"
        "Пример: <code>/remove_user 123456789</code>"
    )
    ADMIN_ADD_USER_WRONG_FORMAT = (
        "❌ Неверный формат команды.\n\n"
        "<b>Использование:</b> /add_user &lt;chat_id&gt; &lt;role&gt;\n"
        "<b>Роли:</b> admin, user\n\n"
        "<б>Пример:</б> /add_user 123456789 user"
    )
    ADMIN_ADD_USER_WRONG_ROLE = "❌ Роль должна быть admin или user"
    ADMIN_ADD_USER_SUCCESS = (
        "✅ Пользователь добавлен!\n\n"
        "<b>Chat ID:</b> <code>{chat_id}</code>\n"
        "<b>Роль:</b> {role}"
    )
    ADMIN_ADD_USER_CHAT_ID_INVALID = "❌ chat_id должен быть числом"
    ADMIN_REMOVE_USER_WRONG_FORMAT = (
        "❌ Неверный формат команды.\n\n"
        "<b>Использование:</b> /remove_user &lt;chat_id&gt;\n\n"
        "<b>Пример:</b> /remove_user 123456789"
    )
    ADMIN_REMOVE_USER_SUCCESS = (
        "✅ Пользователь удалён!\n\n" "<b>Chat ID:</b> <code>{chat_id}</code>"
    )
    ADMIN_REMOVE_USER_CHAT_ID_INVALID = "❌ chat_id должен быть числом"
    ADMIN_LIST_USERS_EMPTY = "📭 Пользователи не найдены."
    ADMIN_LIST_USERS_HEADER = "👥 <b>Список пользователей</b> ({count})\n\n"
    ADMIN_LIST_USERS_ITEM = (
        "• Chat ID: <code>{chat_id}</code>\n"
        "  Роль: {role}\n"
        "  Добавлен: {created_at}\n\n"
    )
    ADMIN_LOGS_TOGGLE_CAPTION = "Логи переключения токенов (CSV)"
    ADMIN_LOGS_ISSUE_CAPTION = "Логи выдачи токенов (CSV)"


# Button texts
class BUTTONS:
    MAIN_APPS = "📱 Приложения"
    MAIN_ISSUE_TOKENS = "💎 Выдать токены"
    MAIN_CREATE_USER = "👥 Создать пользователя"
    ADMIN_USERS = "👥 Пользователи"
    ADMIN_ADD_USER = "➕ Добавить пользователя"
    ADMIN_REMOVE_USER = "➖ Удалить пользователя"
    ADMIN_LIST_USERS = "👥 Список пользователей"
    ADMIN_LOGS = "📄 Скачать логи"
    APPS_REFRESH = "🔄 Обновить"
    APP_DISABLE = "❌ Отключить токены"
    APP_ENABLE = "✅ Включить токены"
    APP_BACK = "🔙 Назад к списку"
    APP_ENABLE_RESTORE = "📥 Восстановить предыдущее"
    APP_ENABLE_MANUAL = "✏️ Ввести вручную"
    APP_BACK_TO_VIEW = "🔙 Назад"


# Emojis
class EMOJI:
    OK = "✅"
    FAIL = "❌"
    APPS = "📱"
    TOKENS = "💎"
    USERS = "👥"
    WRENCH = "🛠"
    ADD = "➕"
    REMOVE = "➖"
    DOC = "📄"
    SEARCH = "🔍"
    WELCOME = "👋"
    INFO = "ℹ️"
    BALANCE = "🏦"
    EDIT = "✏️"
    RESTORE = "📥"


# Лимиты и пороги
class LIMITS:
    TELEGRAM_SAFE_LEN = 3500  # немного меньше 4096 на всякий случай
    MAX_TOKEN_VALUE = 128  # максимальное значение токенов
