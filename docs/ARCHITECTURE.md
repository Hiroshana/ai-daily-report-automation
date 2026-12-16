# Application Architecture

## Current architecture — v0.1.0

A single Python script loads environment variables, reads Google Sheets, selects new rows using `last_row.txt`, advances the checkpoint, invokes Gemini through LangChain and sends an SMTP email.

## Implemented configuration module — Lesson 02

`app/core/config.py` defines `Settings` and creates a validated instance at import time. It resolves the project root using `pathlib`, loads `.env`, allows environment overrides, masks secrets and validates the SMTP port range (1–65535). `scripts/check_config.py` provides an independent diagnostic. The legacy `main.py` still uses its original configuration; integration is pending.

## Implemented logging module — Lesson 02

`app/core/logging_config.py` configures the root logger using `settings.LOG_LEVEL`, a console handler and a UTF-8 rotating file handler. Logs are stored under the project-root `logs/` directory, with a 5 MiB threshold and five backups (approximately 30 MiB total). The formatter includes local system time, severity, logger name and message. HTTPX, HTTPCore and Google API Client loggers are restricted to WARNING and above. `scripts/check_logging.py` independently exercises logging and exception handling. The original reporting entry point has not yet adopted this module. Avoid logging secrets or private records; third-party filtering is not redaction. Single-process logging is the current design.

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
