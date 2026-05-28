import os
import yaml
from pydantic_settings import BaseSettings
from typing import Dict, Any

class Settings(BaseSettings):
    SCHWAB_API_KEY: str = ""
    SCHWAB_API_SECRET: str = ""
    SCHWAB_REDIRECT_URI: str = "https://127.0.0.1"

    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "trading_user"
    DB_PASSWORD: str = "trading_password"
    DB_NAME: str = "trading_db"

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    JWT_SECRET: str = "secret"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
