# Changelog

## 1.0.0 — 23 December 2026 (release candidate)

- Added HTML report template with escaped spreadsheet values and AI summary, local report date, record counts and new-row table.
- Added optional HTML MIME alternative while retaining plain text.
- Integrated HTML rendering into the shared reporting workflow.
- Verified Outlook delivery and checkpoint 9 → 10 on 23 December 2026.
- Prepared portfolio README and cropped demonstration screenshot.
- Includes Lesson 02 and 03 improvements detailed below.

## Development history — Lesson 03

- Added APScheduler 3.x and a standalone `scheduler.py` entry point.
- Added validated `REPORT_HOUR` and `REPORT_MINUTE` settings; reused `APP_TIMEZONE`.
- Scheduled the existing reporting workflow daily, with one concurrent scheduled instance, coalescing and a five-minute misfire grace period.
- Verified automatic execution at 23:30 AEDT on 22 December 2026: one new record, successful AI and SMTP submission, checkpoint 8 → 9, next daily run and clean stop.
- Default reporting time is 09:00 Melbourne time.

## Development history — Lesson 02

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
- Added reusable `EmailService`, `EmailResult` dataclass and `EmailServiceError` using standard-library SMTP, SSL and email modules.
- Added certificate-verified STARTTLS, message validation, unique Message-ID and submission duration logging.
- Added `SMTP_TIMEOUT` (default 30 seconds, range 1–300) to settings and `.env.example`; updated configuration diagnostic.
- Added independent email diagnostic with synthetic records and exit codes 0 and 1; corrected its timeout display to use `service.smtp_timeout`.
- Verified live SMTP acceptance, actual inbox delivery, negative connection tests, input validation and mocked authentication, timeout and recipient refusal failures.
- All 35 Step 07 acceptance criteria confirmed by the developer on 21 December 2026.
- Added `CheckpointService`, immutable `Checkpoint` dataclass and `CheckpointServiceError` with JSON validation, UTC timestamps and atomic persistence.
- Added isolated functional and reliability diagnostics; 17/17 and 20/20 acceptance criteria passed locally, respectively.
- Added ignored runtime data directory with tracked `data/.gitkeep`; removed `last_row.txt` from Git tracking while retaining the local copy until workflow replacement.
- Removed experimental legacy migration utilities after successful testing; the new workflow will start from zero rather than migrate legacy state.
- Integrated all four services in `app/workflows/daily_report.py` and simplified `main.py`.
- Removed local legacy checkpoint; JSON state is created automatically after SMTP acceptance.
- Verified initial six-row run, incremental one-row run, unchanged-data exit and AI failure/recovery (checkpoint 7 → 7 → 8).
- Deferred comprehensive automated tests until after the portfolio MVP; retained existing diagnostics.

## 0.1.0 — Lesson 01

- Google Sheets data retrieval and row-count tracking.
- Gemini summarisation through LangChain.
- SMTP email delivery and environment-based configuration.
- Manual execution through `uv run main.py`.
