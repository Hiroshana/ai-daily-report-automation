# AI Daily Report Automation

A Python portfolio project that turns newly appended Google Sheets records into AI-generated business summaries and delivers HTML email reports, manually or on a daily schedule.

## Features

- Read spreadsheet data and process only new rows.
- Generate summaries using Gemini through LangChain.
- Deliver HTML reports with a plain-text alternative via SMTP STARTTLS.
- Persist progress in a JSON checkpoint only after SMTP acceptance.
- Schedule daily execution with APScheduler and a configurable timezone.
- Centralise configuration with Pydantic Settings and rotating logs.

## Example report

![HTML report received in Outlook, with personal email header cropped](docs/images/html-report.png)

## Architecture

```mermaid
flowchart TD
    A[Manual main.py] --> C[Reporting workflow]
    B[Daily scheduler.py] --> C
    C --> D[Google Sheets]
    D --> E[Select new rows using checkpoint]
    E --> F{New rows?}
    F -->|No| G[Finish]
    F -->|Yes| H[Gemini via LangChain]
    H --> I[HTML report template]
    I --> J[SMTP email]
    J -->|Accepted| K[Save JSON checkpoint]
```

## Technology stack

Python 3.14+, uv, Google Sheets API, LangChain, Gemini, Pydantic Settings, APScheduler 3.x, Python email and SMTP libraries.

## Quick start

Install Python 3.14+ and uv, clone the repository, then run from the project root:

```powershell
uv sync
Copy-Item .env.example .env
```

Configure `.env` using your own credentials. Never commit this file.

| Setting | Purpose |
|---|---|
| GOOGLE_SPREADSHEET_API_KEY | Google Sheets API key |
| GOOGLE_SPREADSHEET_ID | Spreadsheet ID |
| GOOGLE_SHEET_NAME | Worksheet tab name |
| GOOGLE_GEMINI_API_KEY | Gemini API key |
| AI_MODEL / AI_MODEL_PROVIDER | Configured Gemini model / google_genai |
| SENDER_EMAIL / SENDER_PASSWORD / RECIPIENT_EMAIL | SMTP credentials and destination |
| SMTP_SERVER / SMTP_PORT | SMTP host and STARTTLS port (e.g. smtp.gmail.com / 587) |
| APP_TIMEZONE / REPORT_HOUR / REPORT_MINUTE | Daily schedule (default Melbourne, 09:00) |

Enable the Google Sheets API and use a dedicated non-sensitive worksheet accessible to the API key; private Sheets authentication is not implemented. Use a provider-supported SMTP credential (such as a Gmail app password where available). Gemini requests may incur charges or consume quota.

Example worksheet:

| Product Name | Product Id | Price |
|---|---|---:|
| Keyboard | P001 | 25 |
| Mouse | P002 | 15 |

Run once:

```powershell
uv run main.py
```

Or run daily at the configured time:

```powershell
uv run scheduler.py
```

Keep the scheduler process running; Ctrl+C stops it. Do not run manual and scheduled jobs concurrently. On the first run all data rows are new. Subsequent runs process only appended rows. No new rows means no AI call or email.

## Project structure

```text
app/core/       Configuration and logging
app/services/   Sheets, AI, email and checkpoint services
app/templates/  HTML report builder
app/workflows/  Reporting orchestration
scripts/        Independent service diagnostics
data/           Local runtime checkpoint (ignored)
docs/           Architecture and learning notes
main.py         Manual entry point
scheduler.py    Scheduled entry point
```

## Verification

Local practical tests confirmed initial and incremental reporting, unchanged-data skipping, AI failure and recovery, scheduled execution and HTML delivery in Outlook. The final HTML run processed one new record out of ten, advanced the checkpoint from 9 to 10, and took approximately ten seconds. These are observed results, not a performance benchmark.

Checkpoint diagnostics can be run without changing application state:

```powershell
uv run python -m scripts.check_checkpoint_service
uv run python -m scripts.check_checkpoint_reliability
```

## Limitations

This is a learning and portfolio MVP, not a production service. Row-count tracking assumes append-only data and one running process. SMTP acceptance is not a delivery guarantee; a checkpoint failure after acceptance may cause duplicates. Missed schedules while stopped are not replayed. AI summaries require review. Use synthetic data and avoid logging or publishing credentials. Outlook may render the report wider than intended; other clients and plain-text fallback were not independently tested.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Refactoring and reliability](docs/02-refactoring-and-reliability.md)
- [Automatic scheduling](docs/03-automatic-scheduling.md)
- [HTML reports](docs/04-html-email-reports.md)
- [Roadmap](docs/ROADMAP.md)
- [Changelog](CHANGELOG.md)
