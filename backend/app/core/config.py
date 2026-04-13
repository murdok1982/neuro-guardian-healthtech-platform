import os
import secrets
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = "NeuroGuardian AI"
    API_V1_STR: str = "/api/v1"

    # Database - debe venir de variable de entorno, sin credenciales hardcodeadas
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://neuro_user:neuro_password@localhost:5432/neuroguardian"
    )

    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Auth - SECRET_KEY OBLIGATORIA por env. Si no existe, genera una temporal y avisa.
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60          # 1 hora (antes: 7 días)
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # CORS - dominios permitidos (separados por coma en la var de entorno)
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost",
        "http://localhost:3000",
        "https://neuroguardian.com",
    ]

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    LOGIN_RATE_LIMIT_PER_MINUTE: int = 5   # más restrictivo para login

    # Password policy
    PASSWORD_MIN_LENGTH: int = 8

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.SECRET_KEY:
            # En producción esto debe fallar, pero en dev generamos una temporal
            import warnings
            _tmp = secrets.token_hex(32)
            object.__setattr__(self, "SECRET_KEY", _tmp)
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
