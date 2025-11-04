from functools import lru_cache

from pydantic import AliasChoices, BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _parse_csv_ints(value: str | None) -> list[int]:
    if not value:
        return []
    parts = [p.strip() for p in value.split(",") if p.strip()]
    result: list[int] = []
    for p in parts:
        try:
            result.append(int(p))
        except ValueError:
            continue
    return result


class DatabaseSettings(BaseModel):
    host: str = Field(validation_alias=AliasChoices("MYSQL_HOST", "DATABASE__HOST"))
    port: int = Field(
        3306, validation_alias=AliasChoices("MYSQL_PORT", "DATABASE_PORT")
    )
    user: str = Field(validation_alias=AliasChoices("MYSQL_USER", "DATABASE_USER"))
    password: str = Field(
        validation_alias=AliasChoices("MYSQL_PASSWORD", "DATABASE_PASSWORD")
    )
    db: str = Field(validation_alias=AliasChoices("MYSQL_DB", "DATABASE_DB"))
    pool_size: int = Field(
        10, validation_alias=AliasChoices("MYSQL_POOL_SIZE", "DATABASE_POOL_SIZE")
    )

    sqlite_bot_db_path: str = Field(
        "./bot.db",
        validation_alias=AliasChoices(
            "SQLITE_BOT_DB_PATH", "DATABASE_SQLITE_BOT_DB_PATH"
        ),
    )


class SecuritySettings(BaseModel):
    admin_chat_ids: list[int] = Field(default_factory=list)
    allowed_chat_ids: list[int] = Field(default_factory=list)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    bot_token: str = Field(validation_alias=AliasChoices("BOT_TOKEN", "BOT__TOKEN"))
    mysql_host: str = Field(
        validation_alias=AliasChoices("MYSQL_HOST", "DATABASE__HOST", "DATABASE_HOST")
    )
    mysql_port: int = Field(
        3306,
        validation_alias=AliasChoices("MYSQL_PORT", "DATABASE__PORT", "DATABASE_PORT"),
    )
    mysql_user: str = Field(
        validation_alias=AliasChoices("MYSQL_USER", "DATABASE__USER", "DATABASE_USER")
    )
    mysql_password: str = Field(
        validation_alias=AliasChoices(
            "MYSQL_PASSWORD", "DATABASE__PASSWORD", "DATABASE_PASSWORD"
        )
    )
    mysql_db: str = Field(
        validation_alias=AliasChoices("MYSQL_DB", "DATABASE__DB", "DATABASE_DB")
    )
    mysql_pool_size: int = Field(
        10,
        validation_alias=AliasChoices(
            "MYSQL_POOL_SIZE", "DATABASE__POOL_SIZE", "DATABASE_POOL_SIZE"
        ),
    )

    sqlite_bot_db_path: str = Field(
        "./bot.db",
        validation_alias=AliasChoices(
            "SQLITE_BOT_DB_PATH",
            "DATABASE__SQLITE_BOT_DB_PATH",
            "DATABASE_SQLITE_BOT_DB_PATH",
        ),
    )

    admin_chat_ids_env: str | None = Field(
        None,
        validation_alias=AliasChoices("ADMIN_CHAT_IDS", "SECURITY__ADMIN_CHAT_IDS"),
        exclude=True,
    )
    allowed_chat_ids_env: str | None = Field(
        None,
        validation_alias=AliasChoices("ALLOWED_CHAT_IDS", "SECURITY__ALLOWED_CHAT_IDS"),
        exclude=True,
    )

    @property
    def security(self) -> SecuritySettings:
        """Создаём SecuritySettings с данными из env"""
        return SecuritySettings(
            admin_chat_ids=_parse_csv_ints(self.admin_chat_ids_env),
            allowed_chat_ids=_parse_csv_ints(self.allowed_chat_ids_env),
        )

    @property
    def mysql_dsn(self) -> str:
        return f"mysql+aiomysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}"

    @property
    def sqlite_bot_url(self) -> str:
        return f"sqlite+aiosqlite:///{self.sqlite_bot_db_path}"

    @property
    def database(self) -> DatabaseSettings:
        return DatabaseSettings(
            host=self.mysql_host,
            port=self.mysql_port,
            user=self.mysql_user,
            password=self.mysql_password,
            db=self.mysql_db,
            pool_size=self.mysql_pool_size,
            sqlite_bot_db_path=self.sqlite_bot_db_path,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
