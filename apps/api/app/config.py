from functools import lru_cache
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)
    app_env: str = "development"
    log_level: str = "INFO"
    database_url: str = "postgresql+asyncpg://auditor:local-only-change-me@localhost:5432/revenue_leak_auditor"
    redis_url: str = "redis://localhost:6379/0"
    cors_origins: list[str] = ["http://localhost:5173"]
    auth_jwks_url: str = ""
    auth_issuer: str = ""
    auth_audience: str = "authenticated"
    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_origins(cls, value):
        return [v.strip() for v in value.split(",") if v.strip()] if isinstance(value, str) else value
    @property
    def auth_configured(self) -> bool:
        return bool(self.auth_jwks_url and self.auth_issuer)

@lru_cache
def get_settings() -> Settings:
    return Settings()
