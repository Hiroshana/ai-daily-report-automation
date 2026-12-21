import logging

from app.core.logging_config import setup_logging
from app.services.email_service import (
    EmailService,
    EmailServiceError,
)

logger = logging.getLogger(__name__)


def main() -> int:
    """Test the email service independently."""

    setup_logging()

    logger.info("Email service test started.")

    subject = "[TEST] AI Daily Report Automation - Email Service"

    body = """
Hello,

This is a diagnostic email from the AI Daily Report
Automation project.

Sample Business Report
----------------------

Product Name: Laptop
Product ID: P001
Price: 1500

Product Name: Monitor
Product ID: P002
Price: 350

Product Name: Keyboard
Product ID: P003
Price: 90

Total products: 3

This message was generated using sample data.
No Google Sheets or AI requests were performed.

Regards,
AI Daily Report Automation
""".strip()

    try:
        service = EmailService()

        result = service.send(
            subject=subject,
            body=body,
        )

        print("=" * 50)
        print("EMAIL SERVICE CHECK")
        print("=" * 50)

        print(f"Success: {result.success}")
        print(f"Message ID: {result.message_id}")

        print(f"Duration: " f"{result.duration_seconds} seconds")

        print(f"SMTP timeout: {service.smtp_timeout} seconds")

        print("SMTP submission completed successfully.")
        print("=" * 50)

        logger.info("Email service test successful.")

        return 0

    except EmailServiceError as exc:
        logger.error(
            "Email service test failed: %s",
            exc,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
