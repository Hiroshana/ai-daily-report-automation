# Lesson 02 — Refactoring and Application Reliability

Status: In progress.

## Environment review

Python 3.14.5; google-api-python-client 2.204.1; langchain 1.7.0; langchain-google-genai 4.6.0; python-dotenv 1.2.4; transitive Pydantic 2.14.4. The supplied uv tree resolves 61 packages.

Development branch: `feature/lesson-02-refactoring`. The supplied Git status shows it synchronised with origin, with an unstaged `.gitignore` modification.

## Progress checklist

- [x] Create development branch.
- [x] Review environment and existing dependencies.
- [ ] Verify sensitive files are not tracked.
- [ ] Update project metadata and documentation in repository.
- [ ] Implement centralised configuration with pydantic-settings.
- [ ] Create modular Google Sheets, AI, email and checkpoint services.
- [ ] Implement reusable `run_report()` workflow.
- [ ] Add logging and failure handling.
- [ ] Test successful, empty and failed executions.
- [ ] Verify checkpoint remains unchanged when AI or email fails.
- [ ] Document test results and complete lesson.

## Design decisions

Retain the current Gemini, Google Sheets and SMTP integrations. Use a service-based architecture and defer FastAPI, React and PostgreSQL. Retain the row-count checkpoint temporarily for append-only test data; later migrate to unique record tracking.

## Next step

Install pydantic-settings and implement validated configuration. No runtime tests have been performed as part of this review.
