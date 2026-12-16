# Lesson 01 — Basic AI Reporting

## Objective

Learn to integrate Google Sheets, an AI model and email delivery in Python.

## Implementation

- `get_spreadsheet_data()` retrieves rows and selects new records using `last_row.txt`.
- `summarize_with_ai()` invokes Gemini through LangChain.
- `send_email()` creates a plain-text MIME message and sends it using SMTP with STARTTLS.
- `main.py` executes the workflow directly.

## Learning outcomes

Environment variables, API integration, Python functions, AI prompts, JSON-like spreadsheet data, SMTP and local state tracking.

## Known limitations

The checkpoint is saved before AI and email processing. Missing checkpoint files, empty sheets, empty batches and external service failures are not robustly handled. Headers are not passed to the AI function. AI response extraction assumes a specific content format. The Google Sheets API-key implementation is read-only for this workflow. Scheduling is not implemented.

## Status

Baseline implemented according to the developer. External integrations have not been independently runtime-tested during documentation review.
