from app.core.logging_config import setup_logging
from app.workflows.daily_report import run_report


def main() -> int:
    setup_logging()
    return run_report()


if __name__ == "__main__":
    raise SystemExit(main())
