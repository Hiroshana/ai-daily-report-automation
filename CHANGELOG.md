# Changelog

## Unreleased — Lesson 02

- Documentation and project metadata preparation.
- Added centralised configuration with Pydantic Settings (`pydantic-settings>=2.16.4`).
- Added standalone configuration diagnostic, masked credentials and SMTP port validation.
- Local manual tests confirmed successful loading and rejection of an invalid SMTP port.
- Added centralised console and rotating file logging with configurable severity, timestamps and module names.
- Added standalone logging diagnostic and manual tests for severity filtering, exception tracebacks and rotation.
- Restored normal rotation settings: 5 MiB per file and five backups.
- Added reusable Google Sheets service with centralised settings and logging.
- Added `SpreadsheetData` dataclass, computed data row count and empty worksheet handling.
- Added `GoogleSheetsError` and controlled API error reporting without raw request URLs.
- Added independent Google Sheets diagnostic with exit codes 0 and 1.
- Completed five manual functional scenarios; all 18 acceptance criteria confirmed by the developer.
- Planned: AI and email services, safer checkpoints, workflow integration and automated tests.

## 0.1.0 — Lesson 01

- Google Sheets data retrieval and row-count tracking.
- Gemini summarisation through LangChain.
- SMTP email delivery and environment-based configuration.
- Manual execution through `uv run main.py`.
