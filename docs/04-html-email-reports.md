# Lesson 04 — Professional HTML email reports

Implemented and manually tested on 23 December 2026. No new dependencies.

## Implementation

- `app/templates/report_template.py`: builds HTML using `html.escape`, f-strings, `datetime` and `ZoneInfo`.
- `app/services/email_service.py`: optional `html_body`, `EmailMessage.add_alternative` retains plain text.
- `app/workflows/daily_report.py`: renders the report after summarisation and before SMTP submission.

## QA

The local run retrieved 10 rows, selected 1 new row (Wireless Charger, P010, 45), received HTTP 200 from Gemini (0.90 seconds, 241 tokens), obtained SMTP acceptance (4.79 seconds) and advanced the checkpoint from 9 to 10. Outlook screenshot confirms delivery, date, counts, summary, table and footer. All 11 observed acceptance checks passed. Total elapsed time approximately 10 seconds.

![Observed HTML report](images/html-report.png)

## Limitations

Outlook ignored some container width and padding styles. Other email clients and plain-text fallback were not independently tested. No live tests were rerun during source review. Existing checkpoint and scheduling limitations apply.
