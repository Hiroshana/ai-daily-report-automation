# Lesson 02 — Refactoring and Application Reliability

Status: Implementation and essential QA complete (22 December 2026); repository finalisation confirmed in conversation.

## Environment review

Python 3.14.5; google-api-python-client 2.204.1; langchain 1.7.0; langchain-google-genai 4.6.0; python-dotenv 1.2.4; transitive Pydantic 2.14.4. The supplied uv tree resolves 61 packages.

Development branch: `feature/lesson-02-refactoring`. The initial Git status showed an unstaged `.gitignore` modification. At Step 03, the branch was synchronised with origin, with modified `pyproject.toml` and `uv.lock` and new `app/` and `scripts/` directories awaiting commit.

## Progress checklist

- [x] Create development branch.
- [x] Review environment and existing dependencies.
- [x] Verify sensitive files are not tracked.
- [x] Update project metadata and documentation in repository.
- [x] Implement centralised configuration with pydantic-settings.
- [x] Implement and test the Google Sheets service.
- [x] Implement and test the AI summarisation service.
- [x] Implement and test the email service.
- [x] Implement and test the checkpoint service.
- [x] Implement reusable `run_report()` workflow.
- [x] Implement and independently test centralised logging.
- [x] Integrate logging and failure handling into the workflow.
- [x] Test successful, empty and failed executions.
- [x] Verify checkpoint remains unchanged when AI fails. Email failure was tested at service level, not end to end.
- [x] Document test results.
- [ ] Commit, push and final synchronisation.

## Design decisions

Retain the current Gemini, Google Sheets and SMTP integrations. Use a service-based architecture and defer FastAPI, React and PostgreSQL. Retain the row-count checkpoint temporarily for append-only test data; later migrate to unique record tracking.

## Step 03 — Centralised configuration (17 December 2026)

Implemented `app/core/config.py`, package initialisers and `scripts/check_config.py`. The project metadata declares `pydantic-settings>=2.16.4`. The settings class uses `BaseSettings`, `SecretStr`, `Field` and `SettingsConfigDict`. Configuration is loaded relative to the project root, with environment variables taking precedence. SMTP port is an integer constrained to 1–65535. Default timezone is Australia/Melbourne. Secrets are masked, not encrypted.

### Manual acceptance tests

| Test | Result |
|---|---|
| `uv run python -m scripts.check_config` | Passed; configuration loaded |
| SMTP port conversion | Passed; 587, integer |
| API keys and password masking | Passed |
| Temporary `SMTP_PORT=abc` | Passed; expected Pydantic `int_parsing` error |
| Remove temporary override and rerun | Passed per developer confirmation; final output cropped |
| Existing entry point unchanged | Confirmed by developer and Git status |

Source reviewed from the synchronised Drive copy. Tests were performed by the developer locally; external credentials and connections were not tested in this step. Required strings are not yet validated for non-empty values; email format, timezone and log-level validation are deferred. The new settings module is not yet integrated into `main.py`. Step 03 changes are no longer reported as pending in the Step 04 Git status.

## Step 04 — Centralised logging (17 December 2026)

Implemented `app/core/logging_config.py` and `scripts/check_logging.py` using the standard library. No new dependencies were needed. The root logger uses console and rotating UTF-8 file handlers, a shared formatter and the configured `LOG_LEVEL`. The log directory is created automatically. Normal rotation settings are 5 MiB and five backups, verified in the synchronised source. Timestamps use the operating system timezone.

### Manual acceptance tests

| Test | Result | Evidence |
|---|---|---|
| Module import and console logging | Passed | Terminal screenshot |
| INFO excludes DEBUG | Passed | Terminal screenshot |
| Intentional exception traceback and continued execution | Passed | Terminal screenshot |
| Directory creation and file rotation | Passed | Screenshot shows app.log and backups .1–.3 |
| File content verification | Passed | Developer checklist |
| DEBUG and ERROR filtering | Passed | Developer checklist |
| Invalid LOG_LEVEL rejection | Passed | Developer checklist |
| Normal rotation settings restored | Passed | Source review |
| Logs and caches excluded from Git | Passed | Git status and developer checklist |
| Original main.py unchanged | Passed | Git status and developer checklist |

All 13 acceptance criteria were confirmed by the developer. Source reviewed from Google Drive; tests were not independently rerun. Git status showed only the two new Python files as untracked on the synchronised feature branch. Step 04 documentation and repository finalisation were subsequently confirmed by the developer.

### Limitations and follow-up

The logging module is not yet integrated into the reporting workflow. The current getattr-based level validation can accept unrelated integer constants; restrict supported levels during the reliability review. Third-party filtering does not guarantee secret redaction. Multi-process logging and cloud monitoring are deferred. Exclude logs and cache directories from Drive synchronisation; they were still present in the shared copy.

## Step 05 — Google Sheets service (19 December 2026)

Implemented and independently tested `app/services/__init__.py`, `app/services/google_sheets.py` and `scripts/check_google_sheets.py`. No additional dependencies were required. The service separates API access from business logic, reuses settings and logging, returns a dataclass and translates API failures into `GoogleSheetsError`.

### Python concepts introduced

Dataclasses, computed properties (`@property`), nested type hints, constructors, custom exceptions, exception chaining suppression, parameterised logging, `enumerate()` and operating system exit codes.

### Manual acceptance tests

| Test | Actual result | Status |
|---|---|---|
| Normal worksheet | 3 columns, 6 data rows, exit 0 | Passed |
| Invalid worksheet name | HTTP 400, exit 1 | Passed |
| Invalid API key | HTTP 400, exit 1 | Passed |
| Empty worksheet | 0 columns, 0 rows, exit 0 | Passed |
| Headers-only worksheet | 3 columns, 0 rows, exit 0 | Passed |
| Centralised logging | Successful and failed operations recorded | Passed |
| Credential protection | No credentials in displayed output | Passed |
| Configuration restoration | Confirmed by developer | Passed |
| Original entry point and checkpoint unchanged | Confirmed by developer | Passed |
| Git status | Confirmed by developer | Passed |

All 18 acceptance criteria were confirmed by the developer. The initial empty and headers-only tests returned HTTP 400 because the worksheet tabs were missing. After creating `test_empty` and `test_headers_only`, both passed without Python changes. The source and diagnostic were reviewed from the synchronised project copy; live tests were performed locally by the developer, not independently rerun.

### Checkpoint compatibility and limitations

The legacy checkpoint includes the header row; `SpreadsheetData.total_rows` excludes it. Step 08 adopts a fresh data-row checkpoint instead of migrating the legacy count. Existing test records may be reported again. The service is read-only and not yet integrated into `main.py`. Private authentication, explicit network timeouts, retries, numeric normalisation and automated tests are deferred. Keep logs and caches out of shared folders and Git.

## Step 06 — AI summarisation service (19 December 2026)

Implemented `app/services/ai_service.py` and `scripts/check_ai_service.py` using existing LangChain and Gemini dependencies. Step 05 documentation, Git push and Drive synchronisation were confirmed by the developer before this step.

### Python concepts introduced

Dataclasses, nullable type hints, static methods, JSON serialisation, system and human messages, response normalisation, custom exceptions, optional metadata, elapsed-time measurement and diagnostic exit codes.

### Manual acceptance tests

| Test | Observed result |
|---|---|
| Valid Gemini request | HTTP 200, exit 0 |
| Invalid API key | HTTP 400, GoogleInvalidRequestError, exit 1 |
| Invalid model | HTTP 404, GoogleModelNotFoundError, exit 1 |
| Unsupported provider | Controlled exception, exit 1 |
| Restored configuration | HTTP 200, successful diagnostic log |
| String, single and multiple text blocks | Correct normalised text |
| Empty response list | Empty string |
| Empty rows and empty headers | Expected validation errors |
| Logging and token metadata | Recorded successfully |
| Credential exposure | No credentials visible in supplied output |
| Final improved prompt | Correct product data, no assumed currency or email subject, exit 0 |
| Git status | Only two new Python files untracked in supplied status |

All 25 original acceptance criteria were confirmed by the developer. The final prompt adds rules against assumed currencies, units and quantities, identifies unavailable information and excludes an email subject line. The final sample output followed these rules.

### Observed performance

| Run | Duration (seconds) | Total tokens |
|---|---:|---:|
| Initial | 1.56 | 310 |
| Restored configuration | 0.89 | 300 |
| Improved prompt | 0.99 | 335 |

Final run: 194 input tokens and 141 output tokens. Three-run mean duration approximately 1.15 seconds and mean usage 315 tokens. These are small-sample observations, not benchmarks.

### Source review and limitations

Both synchronised Python files were inspected and parsed for syntax. Live tests were performed locally by the developer, not independently rerun. The service supports Gemini only; Ollama and other providers remain planned. Explicit timeouts, retries, input limits, automated tests and further third-party logging controls are deferred. Prompt compliance and factual accuracy are not guaranteed; use deterministic code for authoritative calculations. No workflow integration or checkpoint changes were made in this step. Keep logs and caches out of shared folders.

## Step 07 — Email Service (21 December 2026)

Status: Implementation, QA and repository finalisation complete. Step 06 documentation, Git push and Drive synchronisation were confirmed before this milestone.

### Files changed

| File | Change |
|---|---|
| `app/services/email_service.py` | New reusable service, result dataclass and custom exception |
| `scripts/check_email_service.py` | New independent SMTP diagnostic |
| `app/core/config.py` | Added validated `SMTP_TIMEOUT` |
| `.env.example` | Added `SMTP_TIMEOUT=30` |
| `scripts/check_config.py` | Display configured SMTP timeout |

No new dependencies were required. The original `main.py` and `last_row.txt` remain unchanged per developer QA.

### Python concepts introduced

- `smtplib.SMTP` and context managers: establish and clean up SMTP connections.
- `ssl.create_default_context()`: certificate and hostname verification for STARTTLS.
- `EmailMessage`, `formatdate()` and `make_msgid()`: construct message headers and plain-text content.
- `SecretStr.get_secret_value()`: extract the password only when needed for login.
- Dataclasses and type hints: return a structured `EmailResult` instead of an unstructured value.
- `perf_counter()`: measure elapsed operation time using a monotonic clock.
- Exception ordering: handle specific SMTP, TLS and timeout errors before general network errors.
- `unittest.mock.patch()` and `side_effect`: simulate failures without contacting a real SMTP server.

### Configuration and execution

```python
SMTP_TIMEOUT: int = Field(default=30, ge=1, le=300)
```

```bash
uv run python -m scripts.check_config
uv run python -m scripts.check_email_service
```

The second command sends a real email containing synthetic product records. It does not access Google Sheets, call Gemini or update checkpoints. Use a test mailbox. The configured timeout applies to socket operations rather than the total execution time.

### Manual and mocked acceptance tests

| Test | Observed result |
|---|---|
| Initial live SMTP submission | Success, exit 0, 5.91 seconds |
| Invalid password scenario | SMTPServerDisconnected, controlled error, exit 1 |
| Invalid SMTP hostname | gaierror, controlled error, exit 1 |
| Unavailable SMTP connection | ConnectionRefusedError, controlled error, exit 1 |
| Invalid SMTP timeout | Pydantic ValidationError, exit 1 |
| Restored configuration | Configuration loaded successfully |
| Recovery SMTP submission | Success, exit 0, 5.11 seconds |
| Valid message construction | text/plain |
| Empty subject/body and whitespace-only subject | Expected validation errors |
| Subject header injection | Line breaks rejected |
| Mocked timeout | Email operation timed out |
| Mocked recipient refusal | SMTP server refused the recipient |
| Mocked authentication failure (535) | Email authentication failed |
| Configuration diagnostic | Timeout displayed as 30 seconds; credentials masked |
| Final corrected diagnostic | Success, exit 0, 4.72 seconds |
| Inbox delivery | Received diagnostic email; subject and body verified |
| Logging and credential protection | Expected operation logs; no credentials visible in supplied output |
| Git status and unchanged legacy workflow | Confirmed by developer |

All 35 acceptance criteria were confirmed by the developer. The invalid-password live test resulted in a disconnection rather than the expected authentication exception; the specific authentication handler was subsequently verified using a mock. The cause of the live disconnection was not independently established.

### Diagnostic correction

Source review identified an undefined `settings` reference in `scripts/check_email_service.py` after email submission. The diagnostic was corrected to display `service.smtp_timeout`, avoiding a potential NameError after a successful send. The final execution confirmed the timeout display, successful SMTP acceptance and exit code 0. The inbox screenshot confirmed delivery and content. The email client reported removing extra line breaks; this was not an SMTP failure.

### Observed performance

| Run | Duration (seconds) |
|---|---:|
| Initial | 5.91 |
| Recovery | 5.11 |
| Final | 4.72 |

Mean: approximately 5.25 seconds. Minimum: 4.72 seconds; maximum: 5.91 seconds. These three observations are diagnostic measurements, not a formal benchmark.

### Source review and limitations

The service, settings, environment template and diagnostics were reviewed from the synchronised project copy. The final correction and delivery were verified from developer screenshots and confirmation; live SMTP tests were not independently rerun. Manual mocked tests are not yet a persistent automated test suite. SMTP acceptance does not guarantee delivery, and failure after acceptance can create uncertainty about whether a retry will duplicate a message. No retry policy or exactly-once delivery guarantee is implemented. TLS failure handling exists but a dedicated TLS failure test is deferred. Stronger email-address validation, HTML reports and workflow integration remain future work. Keep credentials, runtime logs and real recipient details out of portfolio documentation.

## Step 08 — Checkpoint Service (21 December 2026)

Status: Implementation and QA complete; source review complete with a minor correction recommended. Repository finalisation pending.

### Files and design

- `app/services/checkpoint_service.py`: immutable `Checkpoint`, custom exception, JSON persistence and new-row selection.
- `scripts/check_checkpoint_service.py`: functional diagnostic.
- `scripts/check_checkpoint_reliability.py`: reliability diagnostic.
- `data/.gitkeep`: tracked directory placeholder; runtime JSON ignored.

No new dependencies. `processed_rows` counts data records, not headers. Missing state starts at zero; persisted state contains version 1 and a UTC timestamp. Atomic replacement protects the previous file from ordinary write failures. Invalid state and backwards movement are rejected.

### Python concepts

Frozen dataclasses, pathlib, JSON serialisation, UTC-aware datetime, list slicing, temporary files, atomic replacement, exception handling and mocking filesystem failures.

### QA results

| Verification | Result |
|---|---|
| Functional diagnostic | 17/17 acceptance criteria passed |
| Reliability diagnostic | 17 scripted scenarios passed; 20/20 acceptance criteria |
| Invalid counts, backwards movement, shorter worksheet | Rejected |
| Invalid JSON, missing fields, unsupported version and timestamps | Rejected |
| Simulated read, write and replacement failures | Handled; original state preserved |
| Temporary file cleanup and recovery | Passed |
| Runtime directory | Only `.gitkeep` |
| Legacy checkpoint | Removed from Git tracking; local value 7 retained |

Tests were run locally by the developer. The three retained Python files and Drive directory contents were reviewed; tests were not independently rerun. The review recommends adding `UnicodeError` to the `load()` read exception handler; application and regression verification are pending.

### Simplification decision

Experimental migration utilities passed their tests but were removed because this is a learning project, not a production migration. Start from zero in Step 09, allowing all six existing test records to be processed again. Keep the local legacy file until `main.py` no longer references it. No manual JSON initialisation or further migration testing is required.

### Limitations

Append-only data and single-process execution are assumed. A missing checkpoint restarts processing. SMTP acceptance followed by a failed checkpoint write can cause duplicate reports; exactly-once delivery is not guaranteed.

## Step 09 — Reporting workflow (22 December 2026)

Implemented `app/workflows/daily_report.py` with reusable `run_report()` and a minimal `main.py` that configures logging and returns the workflow exit code. Removed the local legacy checkpoint. No new dependencies.

The workflow retrieves data, selects new rows, skips AI and email when no rows remain, generates a Gemini summary, submits an SMTP email and saves the total data-row count only after acceptance. Controlled service errors return 1; success or no new rows returns 0.

| Scenario | Observed result |
|---|---|
| Initial run | Six records, email received, checkpoint 6 |
| Incremental run | One new record, SMTP accepted, checkpoint 7 |
| Unchanged worksheet | Zero new records, no AI or SMTP, exit 0 |

## Step 10 — Essential reliability testing (22 December 2026)

| Scenario | Observed result |
|---|---|
| Invalid AI model, eight data rows | HTTP 404, controlled error, no SMTP, exit 1 |
| Checkpoint after failure | Remained 7; timestamp unchanged |
| Correct model restored | HTTP 200, one new row, SMTP accepted, exit 0 |
| Checkpoint after recovery | Advanced to 8, UTC timestamp updated |

Results are from developer terminal and inbox screenshots. The current `main.py` and workflow were reviewed from Drive; live tests were not independently rerun. Subsequent SMTP acceptance was verified in logs, not inbox delivery. End-to-end email failure and concurrency tests are deferred. The earlier Step 08 regression diagnostics passed; invalid UTF-8 was not separately tested. Historical sections describe the implementation state at each step.

## Next step

Daily scheduling with APScheduler is now implemented and tested in Lesson 03. HTML email and portfolio documentation follow. Comprehensive automated tests and additional infrastructure are deferred until after the MVP.
