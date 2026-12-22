# Lesson 03 — Automatic Scheduling

Status: Implementation and practical QA complete; documentation and Git finalisation pending.

## Setup

```powershell
uv add "apscheduler>=3.11,<4"
uv run scheduler.py
```

Installed version: 3.11.4. The uv hardlink fallback warning did not prevent installation.

```dotenv
APP_TIMEZONE=Australia/Melbourne
REPORT_HOUR=9
REPORT_MINUTE=0
```

Pydantic validates hour (0–23) and minute (0–59). The existing timezone field is `APP_TIMEZONE`, not `TIMEZONE`.

## Implementation

The root `scheduler.py` configures `BlockingScheduler`, a daily cron trigger and the existing `run_report()` function. `max_instances=1` prevents overlapping jobs within this scheduler; coalescing combines pending runs and the misfire grace period is 300 seconds. Manual execution remains `uv run main.py`.

## Practical QA — 22 December 2026

| Check | Observed result |
|---|---|
| Startup and timezone | Melbourne, 23:30 test schedule |
| Automatic trigger | 23:30:00 AEDT |
| Spreadsheet | 9 data rows, 1 new |
| Gemini | HTTP 200, 1.27 seconds, 264 tokens |
| SMTP | Accepted, 4.70 seconds |
| Checkpoint | 8 → 9 |
| Completion | 23:30:09 |
| Next run | 23 December at 23:30 AEDT |
| Stop | Scheduler stopped at 23:30:31 |

The practical test passed. Inbox delivery for this particular run was not independently verified. The default example time is 09:00; the private local environment was not inspected.

## Limitations

Keep the process and computer running. No persistent job store or replay of schedules missed while stopped. Avoid simultaneous manual and scheduled runs. APScheduler considers a returned failure code a normal function return; consult workflow error logs for report failures. Existing append-only checkpoint limitations remain. No production deployment or further scheduler tests are required for the MVP.

## Next

Professional HTML email reports, then portfolio release.
