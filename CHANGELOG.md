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
- Added reusable Gemini/LangChain AI summarisation service and `AIResult` dataclass.
- Added structured JSON input, system and human messages, response normalisation and input validation.
- Added controlled `AIServiceError` handling, elapsed time and optional token usage monitoring.
- Added independent AI diagnostic using synthetic product data and exit codes 0 and 1.
- Refined the prompt to avoid assumed currencies, units, quantities and email subject lines.
- All 25 original acceptance criteria confirmed by the developer; final prompt test passed.
- Planned: email service, safer checkpoints, workflow integration and automated tests.

## 0.1.0 — Lesson 01

- Google Sheets data retrieval and row-count tracking.
- Gemini summarisation through LangChain.
- SMTP email delivery and environment-based configuration.
- Manual execution through `uv run main.py`.
