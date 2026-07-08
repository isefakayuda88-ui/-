from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    app_name: str = "Mahjong Hule API"
    database_url: str = "sqlite:///./.local/mahjong_hule.db"
    redis_url: str = "redis://localhost:6379/0"
    queue_url: str = "redis://localhost:6379/1"
    object_storage_endpoint: str = "http://localhost:9000"
    strict_healthcheck: bool = False
    wechat_mock_login: bool = True

    model_config = SettingsConfigDict(env_file=".env.local", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
