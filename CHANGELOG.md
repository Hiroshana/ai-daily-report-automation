# Changelog

## Unreleased — Lesson 02

- Documentation and project metadata preparation.
- Added centralised configuration with Pydantic Settings (`pydantic-settings>=2.16.4`).
- Added standalone configuration diagnostic, masked credentials and SMTP port validation.
- Local manual tests confirmed successful loading and rejection of an invalid SMTP port.
- Added centralised console and rotating file logging with configurable severity, timestamps and module names.
- Added standalone logging diagnostic and manual tests for severity filtering, exception tracebacks and rotation.
- Restored normal rotation settings: 5 MiB per file and five backups.
- Planned: integrate configuration and logging into the reporting workflow, modular services, safer checkpoints and automated tests.

## 0.1.0 — Lesson 01

- Google Sheets data retrieval and row-count tracking.
- Gemini summarisation through LangChain.
- SMTP email delivery and environment-based configuration.
- Manual execution through `uv run main.py`.
