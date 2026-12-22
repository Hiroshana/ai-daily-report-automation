import logging

from zoneinfo import ZoneInfo
from apscheduler.schedulers.blocking import BlockingScheduler

from app.core.config import settings
from app.core.logging_config import setup_logging
from app.workflows.daily_report import run_report

logger = logging.getLogger(__name__)


def main():

    setup_logging()

    scheduler = BlockingScheduler(timezone=ZoneInfo(settings.APP_TIMEZONE))

    scheduler.add_job(
        run_report,
        trigger="cron",
        hour=settings.REPORT_HOUR,
        minute=settings.REPORT_MINUTE,
        id="daily_report",
        name="Daily AI Report",
        max_instances=1,
        coalesce=True,
        misfire_grace_time=300,
    )

    logger.info(
        "Daily report scheduled for %02d:%02d (%s)",
        settings.REPORT_HOUR,
        settings.REPORT_MINUTE,
        settings.APP_TIMEZONE,
    )

    try:
        scheduler.start()

    except KeyboardInterrupt, SystemExit:
        logger.info("Scheduler stopped.")


if __name__ == "__main__":
    main()
