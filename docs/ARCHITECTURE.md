# Application Architecture

## Historical baseline — v0.1.0

A single Python script loads environment variables, reads Google Sheets, selects new rows using `last_row.txt`, advances the checkpoint, invokes Gemini through LangChain and sends an SMTP email.

## Implemented configuration module — Lesson 02

`app/core/config.py` defines `Settings` and creates a validated instance at import time. It resolves the project root using `pathlib`, loads `.env`, allows environment overrides, masks secrets and validates the SMTP port range (1–65535). `scripts/check_config.py` provides an independent diagnostic. The current services use centralised configuration.

## Implemented logging module — Lesson 02

`app/core/logging_config.py` configures the root logger using `settings.LOG_LEVEL`, a console handler and a UTF-8 rotating file handler. Logs are stored under the project-root `logs/` directory, with a 5 MiB threshold and five backups (approximately 30 MiB total). The formatter includes local system time, severity, logger name and message. HTTPX, HTTPCore and Google API Client loggers are restricted to WARNING and above. `scripts/check_logging.py` independently exercises logging and exception handling. The current entry point initialises this module. Avoid logging secrets or private records; third-party filtering is not redaction. Single-process logging is the current design.

## Implemented Google Sheets service — Lesson 02

`app/services/google_sheets.py` defines `GoogleSheetsService`, `SpreadsheetData` and `GoogleSheetsError`. The constructor loads spreadsheet ID, worksheet name and API key from centralised settings and builds a reusable Google Sheets API client. Retrieval quotes the worksheet name for A1 notation and uses read-only values.get operations.

| Attribute | Type | Purpose |
|---|---|---|
| headers | `list[str]` | Column headers |
| rows | `list[list[Any]]` | Data records |
| total_rows | `int` | Computed count excluding the header |

Missing values produce an empty response; a header-only worksheet returns headers and zero records. API errors are translated into a custom exception; HTTP status codes are logged instead of raw exception messages to reduce credential exposure. This is not a guarantee of complete redaction.

`scripts/check_google_sheets.py` initialises logging and exercises the service independently, displaying headers and counts and returning exit code 0 or 1. It does not update checkpoints, send email or call AI.

API-key access is limited to accessible test sheets; private authentication, write-back, explicit timeouts, retries and numeric normalisation remain deferred. The legacy count includes the header; the new checkpoint excludes it. The integrated workflow starts fresh instead of migrating legacy state.

## Implemented AI summarisation service — Lesson 02

`app/services/ai_service.py` defines `AIService`, `AIResult` and `AIServiceError`. The constructor uses centralised model/provider settings and the Gemini secret. Only `google_genai` is supported; model construction does not establish remote credential validity.

`AIService.summarize(headers, rows)` rejects empty headers or rows before invocation, serialises the input as JSON, and sends separate system and human messages through LangChain. `_normalise_response()` accepts strings and lists containing strings or text blocks. Empty normalised output raises a controlled exception. Provider errors are logged by exception type rather than raw exception text.

| AIResult field | Type |
|---|---|
| summary, model, provider | str |
| duration_seconds | float |
| input_tokens, output_tokens, total_tokens | int or None |

Elapsed time is measured with `perf_counter()` around summarisation, excluding model construction. Token metadata is optional. The diagnostic uses synthetic records, reports metrics and returns 0 or 1 for success or handled failure. It does not call other services.

The prompt treats spreadsheet content as data, discourages invented facts and assumed units, and excludes email subject lines. Prompt instructions are not a security boundary or a guarantee of accuracy. Explicit timeouts, retry policies, input limits, provider expansion, third-party log filtering and automated tests remain deferred. Use non-sensitive data for cloud AI calls.

## Implemented Email Service — Lesson 02

`app/services/email_service.py` defines `EmailService`, `EmailResult` and `EmailServiceError`. The constructor reads SMTP server, port, timeout and sender/recipient configuration from centralised settings. The password remains a `SecretStr` until authentication. `send(subject, body)` builds a plain-text `EmailMessage`, rejects blank inputs and subject line breaks, and adds Date and Message-ID headers.

```text
Diagnostic or reporting workflow
  -> EmailService.send(subject, body)
     -> validate and build EmailMessage
     -> SMTP connection (configured timeout)
     -> EHLO -> STARTTLS (default SSL context) -> EHLO
     -> authenticate -> send_message -> close connection
     -> EmailResult or EmailServiceError
```

| EmailResult field | Type | Purpose |
|---|---|---|
| success | bool | Successful SMTP submission |
| message_id | str | Generated message identifier |
| duration_seconds | float | Elapsed SMTP operation time, rounded to two decimals |

The SMTP context manager handles connection cleanup. Authentication, recipient refusal, timeout, TLS and general SMTP/network failures are translated into controlled errors. Logs record operation status, duration and exception type without intentionally logging credentials or message content. `SMTP_TIMEOUT` defaults to 30 seconds and is validated in the range 1–300; it is a socket timeout, not an overall deadline.

`scripts/check_email_service.py` independently sends a synthetic report and returns exit code 0 or 1. The configuration diagnostic also displays the timeout. No additional dependencies are required. The service does not access Sheets, invoke AI or manage checkpoints.

SMTP acceptance is not a delivery guarantee. A connection failure after acceptance or a crash before checkpoint persistence may lead to duplicate reports on retry. Retry policies, delivery tracking, comprehensive automated test suite and stronger address validation remain future work. Message-ID is not an idempotency guarantee.

## Implemented Checkpoint Service — Lesson 02

`app/services/checkpoint_service.py` defines `CheckpointService`, `Checkpoint` (a frozen dataclass) and `CheckpointServiceError`. The default path is `data/checkpoint.json`; a custom path supports isolated testing.

| Method | Responsibility |
|---|---|
| `load()` | Return the stored checkpoint, or zero if absent; validate schema and timestamp |
| `save(processed_rows)` | Validate a non-negative integer, reject backwards movement, persist atomically |
| `get_new_rows(rows)` | Return rows after the saved position; reject a sheet shorter than the checkpoint |

Example persisted state after six records have been processed:

```json
{"version": 1, "processed_rows": 6, "updated_at": "2026-12-21T08:00:00+00:00"}
```

Writes use a temporary file in the destination directory, flush, `os.fsync()` and `os.replace()`, with cleanup on failure. Runtime state is excluded from Git; `data/.gitkeep` preserves the directory. Both diagnostics use temporary directories. No migration utility is retained. Step 09 replaced the original entry point and processed existing rows from zero.

Row-count tracking requires append-only data; edits, reordering and deletions are not reliably detected. Atomic replacement is not concurrency locking. Run only one workflow instance. A failed checkpoint write after SMTP acceptance can cause a duplicate report. The source review recommends catching `UnicodeError` alongside `OSError` in `load()`; the latest checkpoint source was not re-fetched in this final review, so the correction is not independently confirmed.

## Current Lesson 02 architecture

```text
main.py
  app/core/config.py
  app/core/logging_config.py
  app/workflows/daily_report.py
  app/services/google_sheets.py
  app/services/ai_service.py
  app/services/email_service.py
  app/services/checkpoint_service.py
```

The entry point calls a reusable reporting workflow. The workflow validates configuration, retrieves data, skips empty batches, generates a summary with headers, sends email and advances the checkpoint only after SMTP accepts the message. Failures are logged and retain the previous checkpoint. A crash after SMTP acceptance but before checkpoint persistence can still cause duplicate reports; exactly-once delivery is not guaranteed.

## Automatic scheduling — Lesson 03

`scheduler.py` uses APScheduler 3.x `BlockingScheduler` with `ZoneInfo(settings.APP_TIMEZONE)` and a daily cron trigger using `REPORT_HOUR` and `REPORT_MINUTE`. Both entry points call the same `run_report()` workflow. The in-memory scheduler uses `max_instances=1`, `coalesce=True` and `misfire_grace_time=300`. These settings do not coordinate separate processes or replay jobs missed while stopped. The workflow logs handled failures and returns 1; APScheduler itself treats a normal return as successful execution, so its success log is not proof of report delivery.

## Future architecture

HTML email reports are implemented. PostgreSQL, FastAPI and React are deferred until after the portfolio release. Keep the core reporting engine independent of the web interface. Use authenticated Google Sheets access for private data and write-back. Do not expose credentials or real business records in logs or portfolio samples.

## HTML reporting — Lesson 04

`app/templates/report_template.py` builds HTML using escaped values, the configured timezone and inline styles. `EmailService.send(subject, body, html_body=None)` adds a text/html alternative when supplied. The workflow builds the report after AI summarisation and saves the checkpoint only after SMTP acceptance. Both entry points reuse the same workflow. Outlook delivery was verified; cross-client rendering and plain-text fallback remain unverified.
