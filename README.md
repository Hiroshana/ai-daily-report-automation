# AI-Powered Daily Spreadsheet Reporting Automation

A Python-based AI automation project that retrieves new Google Sheets records, generates summaries using Gemini and LangChain, and delivers reports via SMTP email. The long-term goal is a configurable business reporting platform.

## Current functionality (v0.1.0)

- Retrieve spreadsheet data using the Google Sheets API.
- Identify new rows using a local row-count checkpoint.
- Generate AI summaries using Gemini and LangChain.
- Send plain-text email reports via SMTP.
- Load credentials from environment variables.

Execution is currently manual. Google Sheets write-back, scheduling and robust failure handling are planned, not implemented.

## Technology stack

Python 3.14, uv, Google Sheets API, LangChain, Gemini, python-dotenv and SMTP.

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
