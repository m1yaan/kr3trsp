from enum import Enum

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppMode(str, Enum):
    DEV = "DEV"
    PROD = "PROD"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    mode: str = "DEV"
    docs_user: str = "docs_admin"
    docs_password: str = "docs_secret"

    sqlite_path: str = "petrov_kr3.db"

    jwt_secret: str = "petrov-kr3-dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_ttl_minutes: int = 30

    basic_login_user: str = "admin"
    basic_login_password: str = "secret"

    @field_validator("mode")
    @classmethod
    def check_mode(cls, value: str) -> str:
        normalized = value.strip().upper()
        if normalized not in {AppMode.DEV.value, AppMode.PROD.value}:
            raise ValueError(f"MODE must be DEV or PROD, got '{value}'")
        return normalized

    @property
    def dev_mode(self) -> bool:
        return self.mode == AppMode.DEV.value


cfg = Settings()
