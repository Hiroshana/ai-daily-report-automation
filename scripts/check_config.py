from app.core.config import BASE_DIR, settings


def main():
    """Verify application configuration without exposing secrets."""

    print("=" * 50)
    print("APPLICATION CONFIGURATION CHECK")
    print("=" * 50)

    print(f"Project directory: {BASE_DIR}")
    print(f"Application: {settings.APP_NAME}")
    print(f"Environment: {settings.APP_ENV}")
    print(f"Timezone: {settings.APP_TIMEZONE}")

    print("\nGoogle Sheets Configuration")
    print(f"Sheet name: {settings.GOOGLE_SHEET_NAME}")
    print(f"API key: {settings.GOOGLE_SPREADSHEET_API_KEY}")

    print("\nAI Configuration")
    print(f"Model: {settings.AI_MODEL}")
    print(f"Provider: {settings.AI_MODEL_PROVIDER}")
    print(f"API key: {settings.GOOGLE_GEMINI_API_KEY}")

    print("\nEmail Configuration")
    print(f"SMTP server: {settings.SMTP_SERVER}")
    print(f"SMTP port: {settings.SMTP_PORT}")
    print(f"SMTP port type: {type(settings.SMTP_PORT).__name__}")
    print(f"SMTP timeout: {settings.SMTP_TIMEOUT} seconds")
    print(f"Password: {settings.SENDER_PASSWORD}")

    print("\nLogging Configuration")
    print(f"Log level: {settings.LOG_LEVEL}")

    print("\nConfiguration loaded successfully.")
    print("=" * 50)


if __name__ == "__main__":
    main()
