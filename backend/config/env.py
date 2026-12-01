from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = Field(
        default="postgresql+psycopg://persons_user:persons_pass@localhost:5434/persons_db",
        alias="DATABASE_URL",
    )
    django_secret_key: str = Field(default="dev-insecure-secret-key", alias="DJANGO_SECRET_KEY")
    django_debug: bool = Field(default=False, alias="DJANGO_DEBUG")
    django_allowed_hosts: str = Field(
        default="localhost,127.0.0.1,api", alias="DJANGO_ALLOWED_HOSTS"
    )
    cors_allowed_origins: str = Field(default="http://localhost:4200", alias="CORS_ALLOWED_ORIGINS")

    @staticmethod
    def split(value: str) -> list[str]:
        return [item.strip() for item in value.split(",") if item.strip()]


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()
