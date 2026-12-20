from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

API_PREFIX = "/api/v1"
APP_TITLE = "BookNest API"
APP_VERSION = "2.0.0"


class Settings(BaseSettings):
    """Настройки приложения. Читаются из переменных окружения или файла .env, в коде паролей нет."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Пример: postgresql+psycopg://booknest:booknest@localhost:5432/booknest
    database_url: str
    sql_echo: bool = False  # True печатает все SQL-запросы в лог (так проверяем отсутствие N+1)


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
