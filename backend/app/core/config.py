import os
import secrets
import warnings
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    PROJECT_NAME: str = "NeuroGuardian AI"
    API_V1_STR: str = "/api/v1"

    # Database — obligatoria en producción, fallback solo en desarrollo
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")

    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Auth - SECRET_KEY OBLIGATORIA por env. Si no existe, falla en prod o genera temporal en dev.
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS - dominios permitidos
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost",
        "http://localhost:3000",
        "https://neuroguardian.com",
    ]

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    LOGIN_RATE_LIMIT_PER_MINUTE: int = 5

    # Password policy
    PASSWORD_MIN_LENGTH: int = 8

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.DATABASE_URL:
            if os.getenv("ENVIRONMENT", "development") == "production":
                raise RuntimeError(
                    "DATABASE_URL es obligatoria en producción. "
                    "Define la variable de entorno DATABASE_URL."
                )
            object.__setattr__(
                self,
                "DATABASE_URL",
                "postgresql://neuro_user:neuro_password@localhost:5432/neuroguardian",
            )
            warnings.warn(
                "DATABASE_URL no está definida. Usando fallback de desarrollo.",
                UserWarning,
                stacklevel=2,
            )
        if not self.SECRET_KEY:
            if os.getenv("ENVIRONMENT", "development") == "production":
                raise RuntimeError(
                    "SECRET_KEY es obligatoria en producción. "
                    "Define la variable de entorno SECRET_KEY "
                    "(genera con: openssl rand -hex 32)."
                )
            object.__setattr__(self, "SECRET_KEY", secrets.token_hex(32))
            warnings.warn(
                "SECRET_KEY no está definida en las variables de entorno. "
                "Se generó una clave temporal (los tokens no sobrevivirán reinicios). "
                "Define SECRET_KEY en tu archivo .env para producción.",
                UserWarning,
                stacklevel=2,
            )

    class Config:
        case_sensitive = True


settings = Settings()
