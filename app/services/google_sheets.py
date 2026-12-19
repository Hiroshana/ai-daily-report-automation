
import logging
from dataclasses import dataclass
from typing import Any

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.core.config import settings


logger = logging.getLogger(__name__)


class GoogleSheetsError(Exception):
    """Raised when a Google Sheets operation fails."""


@dataclass
class SpreadsheetData:
    """Structured spreadsheet response."""

    headers: list[str]
    rows: list[list[Any]]

    @property
    def total_rows(self) -> int:
        """Return the number of data rows."""
        return len(self.rows)


class GoogleSheetsService:
    """Service responsible for reading Google Sheets data."""

    def __init__(self) -> None:
        self.spreadsheet_id = settings.GOOGLE_SPREADSHEET_ID
        self.sheet_name = settings.GOOGLE_SHEET_NAME

        try:
            self.client = build(
                "sheets",
                "v4",
                developerKey=(
                    settings.GOOGLE_SPREADSHEET_API_KEY
                    .get_secret_value()
                ),
                cache_discovery=False,
            )

            logger.debug("Google Sheets client initialised.")

        except Exception:
            logger.error(
                "Unable to initialise Google Sheets client."
            )
            raise GoogleSheetsError(
                "Google Sheets client initialisation failed."
            ) from None

    def get_spreadsheet_data(self) -> SpreadsheetData:
        """Retrieve spreadsheet headers and data rows."""

        logger.info("Retrieving Google Sheets data.")

        # Quote the sheet name for A1 notation.
        sheet_range = "'" + self.sheet_name.replace("'", "''") + "'"

        try:
            response = (
                self.client.spreadsheets()
                .values()
                .get(
                    spreadsheetId=self.spreadsheet_id,
                    range=sheet_range,
                )
                .execute()
            )

            all_rows = response.get("values", [])

            if not all_rows:
                logger.warning("Spreadsheet is empty.")

                return SpreadsheetData(
                    headers=[],
                    rows=[],
                )

            headers = [str(value) for value in all_rows[0]]
            rows = all_rows[1:]

            logger.info(
                "Spreadsheet retrieved successfully. "
                "Columns: %d, Data rows: %d",
                len(headers),
                len(rows),
            )

            return SpreadsheetData(
                headers=headers,
                rows=rows,
            )

        except HttpError as exc:
            status_code = exc.resp.status

            logger.error(
                "Google Sheets API request failed. "
                "HTTP status: %s",
                status_code,
            )

            raise GoogleSheetsError(
                f"Google Sheets API failed (HTTP {status_code})."
            ) from None

        except Exception:
            logger.error(
                "Unexpected error retrieving spreadsheet data."
            )

            raise GoogleSheetsError(
                "Unable to retrieve spreadsheet data."
            ) from None
