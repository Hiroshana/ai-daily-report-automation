
import logging

from app.core.logging_config import setup_logging


logger = logging.getLogger(__name__)


def main() -> None:
    """Test the centralised logging configuration."""

    setup_logging()

    logger.debug("This is a DEBUG message.")
    logger.info("This is an INFO message.")
    logger.warning("This is a WARNING message.")
    logger.error("This is an ERROR message.")
    logger.critical("This is a CRITICAL message.")

    # Test exception logging.
    try:
        result = 10 / 0
    except ZeroDivisionError:
        logger.exception(
            "An intentional test exception occurred."
        )

    logger.info("Logging test completed successfully.")


if __name__ == "__main__":
    main()
