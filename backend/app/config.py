from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://ards:password@localhost:5432/ards"
    REDIS_URL: str = "redis://localhost:6379/0"
    SECRET_KEY: str = "change-this-secret-key"
    ENCRYPTION_KEY: str = "change-this-32-byte-key-here!!!"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    SMTP_HOST: str = "smtp.example.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = "reports@bank.com"
    SMTP_FROM_NAME: str = "ARDS Report System"
    REPORT_FILES_PATH: str = "./reports"
    DEFAULT_MAX_ROWS: int = 50000
    DEFAULT_QUERY_TIMEOUT: int = 300

    class Config:
        env_file = ".env"

settings = Settings()
