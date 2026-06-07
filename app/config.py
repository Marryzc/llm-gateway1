from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/llm_gateway"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "change-me"
    encryption_key: str = "change-me"
    app_env: str = "development"
    cors_origins: str = "http://localhost:8000"
    log_level: str = "INFO"

    max_connections_per_user: int = 10
    max_platform_keys_per_user: int = 5
    rate_limit_per_minute: int = 60
    usage_log_retention_days: int = 30

    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    login_max_attempts: int = 5
    login_lockout_minutes: int = 15

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
