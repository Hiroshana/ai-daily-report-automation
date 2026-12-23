import logging
from app.templates.report_template import build_html_report

from app.services.google_sheets import (
    GoogleSheetsService,
    GoogleSheetsError,
)

from app.services.checkpoint_service import (
    CheckpointService,
    CheckpointServiceError,
)

from app.services.ai_service import (
    AIService,
    AIServiceError,
)

from app.services.email_service import (
    EmailService,
    EmailServiceError,
)

logger = logging.getLogger(__name__)


def run_report() -> int:
    """Retrieve, summarise and email new spreadsheet records."""

    logger.info("Daily reporting workflow started.")

    try:
        # 1. Retrieve spreadsheet data
        sheets_service = GoogleSheetsService()
        spreadsheet = sheets_service.get_spreadsheet_data()

        # 2. Identify new records
        checkpoint_service = CheckpointService()

        new_rows = checkpoint_service.get_new_rows(spreadsheet.rows)

        if not new_rows:
            logger.info("No new records to process.")
            return 0

        logger.info(
            "Processing %s new records.",
            len(new_rows),
        )

        # 3. Generate AI summary
        ai_service = AIService()

        ai_result = ai_service.summarize(
            headers=spreadsheet.headers,
            rows=new_rows,
        )

        # 4. Build and send email report
        html_report = build_html_report(
            headers=spreadsheet.headers,
            rows=new_rows,
            summary=ai_result.summary,
            total_rows=spreadsheet.total_rows,
        )

        email_service = EmailService()

        email_result = email_service.send(
            subject="AI Daily Spreadsheet Report",
            body=ai_result.summary,
            html_body=html_report,
        )

        if not email_result.success:
            raise EmailServiceError("Email submission was unsuccessful.")

        # 5. Update checkpoint after successful email
        checkpoint_service.save(processed_rows=spreadsheet.total_rows)

        logger.info(
            "Report completed successfully. Records processed: %s",
            len(new_rows),
        )

        return 0

    except (
        GoogleSheetsError,
        CheckpointServiceError,
        AIServiceError,
        EmailServiceError,
    ) as exc:

        logger.error("Reporting workflow failed: %s", exc)

        return 1
