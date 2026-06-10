# app/config.py
from pydantic_settings import BaseSettings
from functools import lru_cache
import os

# Resolve .env relative to this file, not cwd — works wherever uvicorn is launched from
_ENV_FILE = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
)


class Settings(BaseSettings):
    DB_HOST:     str = "127.0.0.1"
    DB_PORT:     int = 5433
    DB_USER:     str = "yugabyte"
    DB_PASSWORD: str = "yugabyte"
    DB_NAME:     str = "expense_tracker"

    APP_NAME:    str  = "Expense Tracker API"
    DEBUG:       bool = True
    HOST:        str  = "0.0.0.0"
    PORT:        int  = 8000

    SECRET_KEY:                  str = "techstar_super_secret_key_2024"
    ALGORITHM:                   str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7   # 7 days

    FRONTEND_URL: str = "http://localhost:8000"

    class Config:
        env_file = _ENV_FILE
        extra    = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()