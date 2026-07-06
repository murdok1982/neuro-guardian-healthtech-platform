import os
import secrets
import warnings
from typing import Any, Dict

from dotenv import load_dotenv
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(case_sensitive=True, env_file=".env", extra="ignore")

    PROJECT_NAME: str = "NeuroGuardian AI"
    API_V1_STR: str = "/api/v1"
    API_V2_STR: str = "/api/v2"

    # Database
    DATABASE_URL: str = Field(default="")

    # Slow query log threshold in ms
    SLOW_QUERY_MS: int = Field(default=100)

    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0")

    # Auth
    SECRET_KEY: str = Field(default="")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS — desde env como comma-separated
    ALLOWED_ORIGINS_CSV: str = Field(
        default="http://localhost,http://localhost:3000,https://neuroguardian.com",
        alias="ALLOWED_ORIGINS",
    )

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    LOGIN_RATE_LIMIT_PER_MINUTE: int = 5

    # Password policy
    PASSWORD_MIN_LENGTH: int = 8

    # Entorno y operacion
    LOG_LEVEL: str = Field(default="INFO")
    ENVIRONMENT: str = Field(default="development")
    UVICORN_WORKERS: int = Field(default=4)
    LOCATION_TTL_SECONDS: int = Field(default=300)
    MAX_PENDING_INVITATIONS: int = Field(default=10)

    # API Version header
    API_VERSION: str = "1.0.0"

    # Correlation ID config
    CORRELATION_ID_HEADER: str = "X-Correlation-ID"

    # Tracing
    JAEGER_URL: str = Field(default="http://jaeger:4318")

    @property
    def ALLOWED_ORIGINS(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS_CSV.split(",") if o.strip()]

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        if v:
            return v
        env = os.getenv("ENVIRONMENT", "development")
        if env == "production":
            raise RuntimeError(
                "DATABASE_URL es obligatoria en producción. "
                "Define la variable de entorno DATABASE_URL."
            )
        warnings.warn(
            "DATABASE_URL no está definida. Usando fallback sqlite:///:memory: "
            "SOLO para desarrollo local. NO USAR EN PRODUCCIÓN.",
            UserWarning,
            stacklevel=2,
        )
        return "sqlite:///:memory:"

    @field_validator("SECRET_KEY", mode="before")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if v:
            return v
        env = os.getenv("ENVIRONMENT", "development")
        if env == "production":
            raise RuntimeError(
                "SECRET_KEY es obligatoria en producción. "
                "Define la variable de entorno SECRET_KEY "
                "(genera con: openssl rand -hex 32)."
            )
        warnings.warn(
            "SECRET_KEY no está definida en las variables de entorno. "
            "Se generó una clave temporal (los tokens no sobrevivirán reinicios). "
            "Define SECRET_KEY en tu archivo .env para producción.",
            UserWarning,
            stacklevel=2,
        )
        return secrets.token_hex(32)


settings = Settings()
