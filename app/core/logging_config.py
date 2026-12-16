import logging
from logging.handlers import RotatingFileHandler

from app.core.config import BASE_DIR, settings

LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "app.log"


def setup_logging() -> None:
    """Configure centralised application logging."""

    # Create the log directory if it does not exist.
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    # Convert the configured logging level.
    log_level = getattr(
        logging,
        settings.LOG_LEVEL.upper(),
        None,
    )

    if not isinstance(log_level, int):
        raise ValueError("Invalid LOG_LEVEL configuration.")

    # Define the log message format.
    formatter = logging.Formatter(
        fmt=("%(asctime)s | %(levelname)-8s | " "%(name)s | %(message)s"),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console logging.
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # Rotating file logging.
    file_handler = RotatingFileHandler(
        filename=LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    # Configure the root logger.
    logging.basicConfig(
        level=log_level,
        handlers=[
            console_handler,
            file_handler,
        ],
        force=True,
    )

    # Reduce unnecessary third-party logging.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("googleapiclient").setLevel(logging.WARNING)
