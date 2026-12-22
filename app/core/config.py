from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Centralised application configuration."""

    # Application
    APP_NAME: str = "AI Daily Report Automation"
    APP_ENV: str = "development"
    APP_TIMEZONE: str = "Australia/Melbourne"

    # Google Sheets
    GOOGLE_SPREADSHEET_API_KEY: SecretStr
    GOOGLE_SPREADSHEET_ID: str
    GOOGLE_SHEET_NAME: str

    # AI configuration
    GOOGLE_GEMINI_API_KEY: SecretStr
    AI_MODEL: str = "gemini-3.5-flash-lite"
    AI_MODEL_PROVIDER: str = "google_genai"

    # Email configuration
    SENDER_EMAIL: str
    SENDER_PASSWORD: SecretStr
    RECIPIENT_EMAIL: str

    # SMTP configuration
    SMTP_SERVER: str
    SMTP_PORT: int = Field(default=587, ge=1, le=65535)
    SMTP_TIMEOUT: int = Field(default=30, ge=1, le=300)

    # Logging
    LOG_LEVEL: str = "INFO"

    # Scheduling configuration
    REPORT_HOUR: int = Field(default=9, ge=0, le=23)
    REPORT_MINUTE: int = Field(default=0, ge=0, le=59)

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        hide_input_in_errors=True,
    )


settings = Settings()
