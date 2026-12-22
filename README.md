# AI-Powered Daily Spreadsheet Reporting Automation

A Python-based AI automation project that retrieves new Google Sheets records, generates summaries using Gemini and LangChain, and delivers reports via SMTP email. The long-term goal is a configurable business reporting platform.

## Current functionality (v0.1.0)

- Retrieve spreadsheet data using the Google Sheets API.
- Identify new rows using a local row-count checkpoint.
- Generate AI summaries using Gemini and LangChain.
- Send plain-text email reports via SMTP.
- Load credentials from environment variables.

Execution is currently manual. Google Sheets write-back, scheduling and robust failure handling are planned, not implemented.

## Configuration module (Lesson 02, Step 03)

A standalone Pydantic Settings module now loads configuration from the project-root `.env`, validates SMTP port values and masks API keys and passwords using `SecretStr`. Run `uv run python -m scripts.check_config` to verify configuration without external API calls. The original reporting script has not yet been migrated to this module.

## Logging module (Lesson 02, Step 04)

Centralised console and rotating file logging is implemented and independently tested. Set `LOG_LEVEL=INFO` in `.env` and run `uv run python -m scripts.check_logging`. This diagnostic intentionally logs a division-by-zero exception. Logs are written to `logs/app.log`, with a 5 MiB rotation threshold and five backups. Keep runtime logs out of Git and shared folders. Integration into `main.py` is pending.

## Google Sheets service (Lesson 02, Step 05)

`app/services/google_sheets.py` provides reusable read-only spreadsheet retrieval using centralised settings and logging. `SpreadsheetData` is a dataclass containing headers, data rows and a computed `total_rows` property. Empty and headers-only worksheets are valid results. API failures are translated into `GoogleSheetsError`.

Run the independent diagnostic:

```bash
uv run python -m scripts.check_google_sheets
```

The diagnostic displays headers and row counts, not business records. Exit code 0 indicates successful retrieval (including empty sheets); exit code 1 indicates a handled service failure. Normal retrieval, invalid sheet names, invalid API keys, empty sheets and headers-only sheets passed manual testing. Integration into `main.py` is pending.

## AI summarisation service (Lesson 02, Step 06)

`app/services/ai_service.py` uses the configured Gemini model through LangChain, serialises headers and rows as JSON, separates system instructions from data, and normalises text and text-block responses. `AIResult` includes the summary, model, provider, elapsed time and optional token counts. Empty inputs and unusable responses are rejected; provider failures are translated into `AIServiceError`.

Run the independent diagnostic with synthetic data:

```bash
uv run python -m scripts.check_ai_service
```

This makes a real Gemini request (quota or charges may apply), but does not access Google Sheets, send email or change checkpoints. Exit codes: 0 success, 1 handled service failure. Only `google_genai` is currently supported. The improved prompt avoids assumed currencies and email subject lines in the observed test. AI output still requires validation. Integration into `main.py` is pending.

## Email service (Lesson 02, Step 07)

`app/services/email_service.py` provides reusable plain-text SMTP submission using centralised configuration and logging. It validates the subject and body, rejects subject line breaks, uses certificate-verified STARTTLS and returns an `EmailResult` containing success, Message-ID and elapsed seconds. Failures are translated into `EmailServiceError`.

Configure `SMTP_SERVER`, `SMTP_PORT`, `SMTP_TIMEOUT`, `SENDER_EMAIL`, `SENDER_PASSWORD` and `RECIPIENT_EMAIL` in `.env`. The timeout defaults to 30 seconds and accepts integers from 1 to 300; it applies to socket operations, not the entire report execution. Use a dedicated test mailbox and provider-supported credentials.

```bash
uv run python -m scripts.check_email_service
```

This sends a real diagnostic email using synthetic data; it does not call Google Sheets or Gemini or modify checkpoints. Exit code 0 indicates SMTP acceptance and successful diagnostic completion; exit code 1 indicates a handled service failure. SMTP acceptance alone does not guarantee inbox delivery. Actual inbox delivery and message content were confirmed during manual QA on 21 December 2026. All 35 acceptance criteria were confirmed. Integration into `main.py` is pending.

## Checkpoint service (Lesson 02, Step 08)

`app/services/checkpoint_service.py` stores the number of successfully processed data rows (excluding headers) in `data/checkpoint.json`, with a schema version and UTC timestamp. A missing file starts at zero. The service validates stored data, rejects backwards movement and uses atomic file replacement. It assumes an append-only worksheet and one running process.

```bash
uv run python -m scripts.check_checkpoint_service
uv run python -m scripts.check_checkpoint_reliability
```

Both diagnostics use temporary directories and do not change application checkpoints. Functional QA (17 acceptance criteria) and reliability QA (20 acceptance criteria, including 17 scripted scenarios) passed locally. The legacy migration utilities were deliberately removed: this learning project will start fresh when the new workflow is integrated. Existing records may be reported again. No manual JSON initialisation is needed. Until Step 09, the original `main.py` still uses `last_row.txt`.

## Technology stack

Python 3.14, uv, Google Sheets API, LangChain, Gemini, python-dotenv, Pydantic Settings, Python logging and SMTP.

## Getting started

1. Clone the repository and open its root directory.
2. Install uv and run `uv sync`.
3. Copy `.env.example` to `.env` and configure Google Sheets, Gemini and SMTP credentials. Never commit credentials.
4. Use a dedicated, non-sensitive test spreadsheet accessible to the configured API key. The current API-key implementation does not authenticate access to private sheets.
5. Create `last_row.txt` in the project root with `1` if the first row is a header and all existing data rows should be processed. Otherwise enter the verified number of rows already processed.
6. Run `uv run main.py`.

## Current workflow

Google Sheets → new-row selection → AI summary → email delivery.

The original implementation advances its checkpoint before AI and email processing. A failed execution can therefore skip records. Use test data only until Lesson 02 fixes this issue. Row-count tracking also assumes an append-only sheet.

## Development roadmap

See [ROADMAP](docs/ROADMAP.md), [architecture](docs/ARCHITECTURE.md) and [changelog](CHANGELOG.md).

## Learning documentation

- [Lesson 01 — Basic AI reporting](docs/01-basic-ai-reporting.md)
- [Lesson 02 — Refactoring and reliability](docs/02-refactoring-and-reliability.md)

## Project status

Under development. Lesson 01 baseline implemented; Lesson 02 in progress. Intended as a practical learning and portfolio project, not yet production-ready.
