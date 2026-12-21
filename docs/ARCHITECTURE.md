# Application Architecture

## Current architecture — v0.1.0

A single Python script loads environment variables, reads Google Sheets, selects new rows using `last_row.txt`, advances the checkpoint, invokes Gemini through LangChain and sends an SMTP email.

## Implemented configuration module — Lesson 02

`app/core/config.py` defines `Settings` and creates a validated instance at import time. It resolves the project root using `pathlib`, loads `.env`, allows environment overrides, masks secrets and validates the SMTP port range (1–65535). `scripts/check_config.py` provides an independent diagnostic. The legacy `main.py` still uses its original configuration; integration is pending.

## Implemented logging module — Lesson 02

`app/core/logging_config.py` configures the root logger using `settings.LOG_LEVEL`, a console handler and a UTF-8 rotating file handler. Logs are stored under the project-root `logs/` directory, with a 5 MiB threshold and five backups (approximately 30 MiB total). The formatter includes local system time, severity, logger name and message. HTTPX, HTTPCore and Google API Client loggers are restricted to WARNING and above. `scripts/check_logging.py` independently exercises logging and exception handling. The original reporting entry point has not yet adopted this module. Avoid logging secrets or private records; third-party filtering is not redaction. Single-process logging is the current design.

## Implemented Google Sheets service — Lesson 02

`app/services/google_sheets.py` defines `GoogleSheetsService`, `SpreadsheetData` and `GoogleSheetsError`. The constructor loads spreadsheet ID, worksheet name and API key from centralised settings and builds a reusable Google Sheets API client. Retrieval quotes the worksheet name for A1 notation and uses read-only values.get operations.

| Attribute | Type | Purpose |
|---|---|---|
| headers | `list[str]` | Column headers |
| rows | `list[list[Any]]` | Data records |
| total_rows | `int` | Computed count excluding the header |

Missing values produce an empty response; a header-only worksheet returns headers and zero records. API errors are translated into a custom exception; HTTP status codes are logged instead of raw exception messages to reduce credential exposure. This is not a guarantee of complete redaction.

`scripts/check_google_sheets.py` initialises logging and exercises the service independently, displaying headers and counts and returning exit code 0 or 1. It does not update checkpoints, send email or call AI.

The legacy entry point is unchanged. API-key access is limited to accessible test sheets; private authentication, write-back, explicit timeouts, retries and numeric normalisation remain deferred. Checkpoint migration must account for the header row because the legacy count includes it.

## Implemented AI summarisation service — Lesson 02

`app/services/ai_service.py` defines `AIService`, `AIResult` and `AIServiceError`. The constructor uses centralised model/provider settings and the Gemini secret. Only `google_genai` is supported; model construction does not establish remote credential validity.

`AIService.summarize(headers, rows)` rejects empty headers or rows before invocation, serialises the input as JSON, and sends separate system and human messages through LangChain. `_normalise_response()` accepts strings and lists containing strings or text blocks. Empty normalised output raises a controlled exception. Provider errors are logged by exception type rather than raw exception text.

| AIResult field | Type |
|---|---|
| summary, model, provider | str |
| duration_seconds | float |
| input_tokens, output_tokens, total_tokens | int or None |

Elapsed time is measured with `perf_counter()` around summarisation, excluding model construction. Token metadata is optional. The diagnostic uses synthetic records, reports metrics and returns 0 or 1 for success or handled failure. It does not call other services.

The prompt treats spreadsheet content as data, discourages invented facts and assumed units, and excludes email subject lines. Prompt instructions are not a security boundary or a guarantee of accuracy. Explicit timeouts, retry policies, input limits, provider expansion, third-party log filtering and automated tests remain deferred. Use non-sensitive data for cloud AI calls. The legacy workflow is unchanged.

## Implemented Email Service — Lesson 02

`app/services/email_service.py` defines `EmailService`, `EmailResult` and `EmailServiceError`. The constructor reads SMTP server, port, timeout and sender/recipient configuration from centralised settings. The password remains a `SecretStr` until authentication. `send(subject, body)` builds a plain-text `EmailMessage`, rejects blank inputs and subject line breaks, and adds Date and Message-ID headers.

```text
Diagnostic or future reporting workflow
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

`scripts/check_email_service.py` independently sends a synthetic report and returns exit code 0 or 1. The configuration diagnostic also displays the timeout. No additional dependencies are required. The service does not access Sheets, invoke AI or manage checkpoints. The legacy workflow remains unchanged.

SMTP acceptance is not a delivery guarantee. A connection failure after acceptance or a crash before checkpoint persistence may lead to duplicate reports on retry. Retry policies, delivery tracking, HTML messages, automated test suite and stronger address validation remain future work. Message-ID is not an idempotency guarantee.

## Proposed Lesson 02 architecture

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

## Future architecture

A separate scheduler, PostgreSQL persistence, FastAPI backend and React dashboard are planned. Keep the core reporting engine independent of the web interface. Use authenticated Google Sheets access for private data and write-back. Do not expose credentials or real business records in logs or portfolio samples.
