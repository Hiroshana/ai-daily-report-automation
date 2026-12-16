# Changelog

## Unreleased — Lesson 02

- Documentation and project metadata preparation.
- Added centralised configuration with Pydantic Settings (`pydantic-settings>=2.16.4`).
- Added standalone configuration diagnostic, masked credentials and SMTP port validation.
- Local manual tests confirmed successful loading and rejection of an invalid SMTP port.
- Planned: integrate configuration into the reporting workflow, modular services, logging, safer checkpoints and automated tests.

## 0.1.0 — Lesson 01

- Google Sheets data retrieval and row-count tracking.
- Gemini summarisation through LangChain.
- SMTP email delivery and environment-based configuration.
- Manual execution through `uv run main.py`.
