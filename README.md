# AI-Powered Daily Spreadsheet Reporting Automation

A Python-based AI automation project that retrieves new Google Sheets records, generates summaries using Gemini and LangChain, and delivers reports via SMTP email. The long-term goal is a configurable business reporting platform.

## Current functionality — Lesson 03

- Retrieve spreadsheet data using the Google Sheets API.
- Identify new rows using a local row-count checkpoint.
- Generate AI summaries using Gemini and LangChain.
- Send plain-text email reports via SMTP.
- Load credentials from environment variables.

Manual and automatic daily execution are supported. The integrated workflow preserves the checkpoint on handled AI failures and skips unchanged data. HTML reports are next.

## Configuration module (Lesson 02, Step 03)

A standalone Pydantic Settings module now loads configuration from the project-root `.env`, validates SMTP port values and masks API keys and passwords using `SecretStr`. Run `uv run python -m scripts.check_config` to verify configuration without external API calls. The integrated services use this module.

## Logging module (Lesson 02, Step 04)

Centralised console and rotating file logging is implemented and independently tested. Set `LOG_LEVEL=INFO` in `.env` and run `uv run python -m scripts.check_logging`. This diagnostic intentionally logs a division-by-zero exception. Logs are written to `logs/app.log`, with a 5 MiB rotation threshold and five backups. Keep runtime logs out of Git and shared folders. Integrated into the reporting workflow.

## Google Sheets service (Lesson 02, Step 05)

`app/services/google_sheets.py` provides reusable read-only spreadsheet retrieval using centralised settings and logging. `SpreadsheetData` is a dataclass containing headers, data rows and a computed `total_rows` property. Empty and headers-only worksheets are valid results. API failures are translated into `GoogleSheetsError`.

Run the independent diagnostic:

```bash
uv run python -m scripts.check_google_sheets
```

The diagnostic displays headers and row counts, not business records. Exit code 0 indicates successful retrieval (including empty sheets); exit code 1 indicates a handled service failure. Normal retrieval, invalid sheet names, invalid API keys, empty sheets and headers-only sheets passed manual testing. Integrated into the reporting workflow.

## AI summarisation service (Lesson 02, Step 06)

`app/services/ai_service.py` uses the configured Gemini model through LangChain, serialises headers and rows as JSON, separates system instructions from data, and normalises text and text-block responses. `AIResult` includes the summary, model, provider, elapsed time and optional token counts. Empty inputs and unusable responses are rejected; provider failures are translated into `AIServiceError`.

Run the independent diagnostic with synthetic data:

```bash
uv run python -m scripts.check_ai_service
```

This makes a real Gemini request (quota or charges may apply), but does not access Google Sheets, send email or change checkpoints. Exit codes: 0 success, 1 handled service failure. Only `google_genai` is currently supported. The improved prompt avoids assumed currencies and email subject lines in the observed test. AI output still requires validation. Integrated into the reporting workflow.

## Email service (Lesson 02, Step 07)

`app/services/email_service.py` provides reusable plain-text SMTP submission using centralised configuration and logging. It validates the subject and body, rejects subject line breaks, uses certificate-verified STARTTLS and returns an `EmailResult` containing success, Message-ID and elapsed seconds. Failures are translated into `EmailServiceError`.

Configure `SMTP_SERVER`, `SMTP_PORT`, `SMTP_TIMEOUT`, `SENDER_EMAIL`, `SENDER_PASSWORD` and `RECIPIENT_EMAIL` in `.env`. The timeout defaults to 30 seconds and accepts integers from 1 to 300; it applies to socket operations, not the entire report execution. Use a dedicated test mailbox and provider-supported credentials.

```bash
uv run python -m scripts.check_email_service
```

This sends a real diagnostic email using synthetic data; it does not call Google Sheets or Gemini or modify checkpoints. Exit code 0 indicates SMTP acceptance and successful diagnostic completion; exit code 1 indicates a handled service failure. SMTP acceptance alone does not guarantee inbox delivery. Actual inbox delivery and message content were confirmed during manual QA on 21 December 2026. All 35 acceptance criteria were confirmed. Integrated into the reporting workflow.

## Checkpoint service (Lesson 02, Step 08)

`app/services/checkpoint_service.py` stores the number of successfully processed data rows (excluding headers) in `data/checkpoint.json`, with a schema version and UTC timestamp. A missing file starts at zero. The service validates stored data, rejects backwards movement and uses atomic file replacement. It assumes an append-only worksheet and one running process.

```bash
uv run python -m scripts.check_checkpoint_service
uv run python -m scripts.check_checkpoint_reliability
```

Both diagnostics use temporary directories and do not change application checkpoints. Functional QA (17 acceptance criteria) and reliability QA (20 acceptance criteria, including 17 scripted scenarios) passed locally. The legacy migration utilities and local `last_row.txt` were removed. No manual JSON initialisation is needed.

## Technology stack

Python 3.14, uv, Google Sheets API, LangChain, Gemini, python-dotenv, Pydantic Settings, Python logging, SMTP and APScheduler 3.x.

## Getting started

1. Clone the repository and open its root directory.
2. Install uv and run `uv sync`.
3. Copy `.env.example` to `.env` and configure Google Sheets, Gemini and SMTP credentials. Never commit credentials.
4. Use a dedicated, non-sensitive test spreadsheet accessible to the configured API key. The current API-key implementation does not authenticate access to private sheets.
5. Use a worksheet with headers in the first row and append-only sample records. The first run processes all data rows and creates the JSON checkpoint after successful SMTP submission.
6. Run `uv run main.py`.

## Automatic scheduling

Configure `APP_TIMEZONE=Australia/Melbourne`, `REPORT_HOUR=9` and `REPORT_MINUTE=0` in `.env`. Run `uv run scheduler.py` and keep the process running; press Ctrl+C to stop. Manual execution remains `uv run main.py`. Do not run both simultaneously. Schedules missed while stopped are not replayed.

## Current workflow

Google Sheets → new-row selection → AI summary → SMTP submission → checkpoint save.

No new rows means no AI request or email. Handled service failures return exit code 1; successful or unchanged runs return 0. The checkpoint advances only after SMTP acceptance. A failed checkpoint save after acceptance may cause duplicate reports. Use append-only test data and run one instance at a time.

## Development roadmap

See [ROADMAP](docs/ROADMAP.md), [architecture](docs/ARCHITECTURE.md) and [changelog](CHANGELOG.md).

## Learning documentation

- [Lesson 01 — Basic AI reporting](docs/01-basic-ai-reporting.md)
- [Lesson 02 — Refactoring and reliability](docs/02-refactoring-and-reliability.md)

- [Lesson 03 — Automatic scheduling](docs/03-automatic-scheduling.md)

## Project status

Lessons 01–03 implemented and manually tested. Portfolio MVP in progress; HTML reports are next. Not intended for production use.
