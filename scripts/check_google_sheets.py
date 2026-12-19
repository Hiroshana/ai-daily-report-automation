import logging

from app.core.logging_config import setup_logging
from app.services.google_sheets import (
    GoogleSheetsService,
    GoogleSheetsError,
)

logger = logging.getLogger(__name__)


def main() -> int:
    """Test Google Sheets connectivity independently."""

    setup_logging()

    logger.info("Google Sheets service test started.")

    try:
        service = GoogleSheetsService()

        data = service.get_spreadsheet_data()

        print("=" * 50)
        print("GOOGLE SHEETS SERVICE CHECK")
        print("=" * 50)

        print(f"Total columns: {len(data.headers)}")
        print(f"Total data rows: {data.total_rows}")

        print("\nColumn headers:")

        for index, header in enumerate(
            data.headers,
            start=1,
        ):
            print(f"{index}. {header}")

        print("\nGoogle Sheets service test completed.")
        print("=" * 50)

        logger.info("Google Sheets service test successful.")

        return 0

    except GoogleSheetsError as exc:
        logger.error(
            "Google Sheets service test failed: %s",
            exc,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
