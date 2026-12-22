import json
import logging

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app.core.logging_config import setup_logging

from app.services.checkpoint_service import (
    CheckpointService,
    CheckpointServiceError,
)


logger = logging.getLogger(__name__)


def main() -> int:

    setup_logging()

    logger.info("Checkpoint reliability tests started.")

    passed = 0
    failed = 0

    def run_test(name, operation):

        nonlocal passed, failed

        try:
            operation()

        except Exception as exc:
            failed += 1
            print(f"[FAIL] {name}: {exc}")

        else:
            passed += 1
            print(f"[PASS] {name}")

    def expect_error(operation):

        try:
            operation()

        except CheckpointServiceError:
            return

        raise AssertionError(
            "Expected CheckpointServiceError was not raised."
        )

    with TemporaryDirectory() as directory:

        checkpoint_path = (
            Path(directory) / "checkpoint.json"
        )

        service = CheckpointService(
            file_path=checkpoint_path
        )

        service.save(3)

        original_content = checkpoint_path.read_text(
            encoding="utf-8"
        )

        original_data = json.loads(original_content)

        def verify_original():

            current_content = checkpoint_path.read_text(
                encoding="utf-8"
            )

            if current_content != original_content:
                raise AssertionError(
                    "Original checkpoint was modified."
                )

        def test_invalid_count(value):

            expect_error(
                lambda: service.save(value)
            )

            verify_original()

        def test_invalid_file(content):

            try:
                checkpoint_path.write_text(
                    content,
                    encoding="utf-8",
                )

                expect_error(service.load)

                expect_error(
                    lambda: service.save(5)
                )

                if checkpoint_path.read_text(
                    encoding="utf-8"
                ) != content:
                    raise AssertionError(
                        "Invalid checkpoint was overwritten."
                    )

            finally:
                checkpoint_path.write_text(
                    original_content,
                    encoding="utf-8",
                )

        def test_invalid_field(field, value):

            invalid_data = original_data.copy()

            invalid_data[field] = value

            test_invalid_file(
                json.dumps(invalid_data)
            )

        def test_missing_field():

            invalid_data = original_data.copy()

            del invalid_data["processed_rows"]

            test_invalid_file(
                json.dumps(invalid_data)
            )

        def test_read_failure():

            with patch(
                "pathlib.Path.read_text",
                side_effect=PermissionError(
                    "Simulated read failure"
                ),
            ):
                expect_error(service.load)

            verify_original()

        def test_write_failure():

            with patch(
                "app.services.checkpoint_service.os.fsync",
                side_effect=OSError(
                    "Simulated write failure"
                ),
            ):
                expect_error(
                    lambda: service.save(5)
                )

            verify_original()

        def test_replace_failure():

            with patch(
                "app.services.checkpoint_service.os.replace",
                side_effect=OSError(
                    "Simulated replacement failure"
                ),
            ):
                expect_error(
                    lambda: service.save(5)
                )

            verify_original()

        def test_temporary_cleanup():

            temporary_files = list(
                checkpoint_path.parent.glob(
                    ".checkpoint-*.tmp"
                )
            )

            if temporary_files:
                raise AssertionError(
                    "Temporary checkpoint files remain."
                )

        def test_recovery():

            saved = service.save(5)
            loaded = service.load()

            if saved != loaded:
                raise AssertionError(
                    "Checkpoint recovery failed."
                )

            if loaded.processed_rows != 5:
                raise AssertionError(
                    "Incorrect checkpoint after recovery."
                )

        print("=" * 60)
        print("CHECKPOINT RELIABILITY CHECK")
        print("=" * 60)

        run_test(
            "01 - Negative row count",
            lambda: test_invalid_count(-1),
        )

        run_test(
            "02 - String row count",
            lambda: test_invalid_count("5"),
        )

        run_test(
            "03 - Boolean row count",
            lambda: test_invalid_count(True),
        )

        run_test(
            "04 - Decimal row count",
            lambda: test_invalid_count(3.5),
        )

        run_test(
            "05 - Null row count",
            lambda: test_invalid_count(None),
        )

        run_test(
            "06 - Checkpoint moving backwards",
            lambda: test_invalid_count(2),
        )

        run_test(
            "07 - Spreadsheet smaller than checkpoint",
            lambda: expect_error(
                lambda: service.get_new_rows([
                    ["Laptop", "P001", 1500],
                    ["Monitor", "P002", 350],
                ])
            ),
        )

        run_test(
            "08 - Corrupted JSON",
            lambda: test_invalid_file(
                "{ invalid json"
            ),
        )

        run_test(
            "09 - Missing JSON field",
            test_missing_field,
        )

        run_test(
            "10 - Unsupported checkpoint version",
            lambda: test_invalid_field(
                "version", 99
            ),
        )

        run_test(
            "11 - Invalid timestamp",
            lambda: test_invalid_field(
                "updated_at", "invalid-date"
            ),
        )

        run_test(
            "12 - Non-UTC timestamp",
            lambda: test_invalid_field(
                "updated_at",
                "2026-12-21T15:00:00+11:00",
            ),
        )

        run_test(
            "13 - Simulated read failure",
            test_read_failure,
        )

        run_test(
            "14 - Simulated write failure",
            test_write_failure,
        )

        run_test(
            "15 - Simulated replacement failure",
            test_replace_failure,
        )

        run_test(
            "16 - Temporary file cleanup",
            test_temporary_cleanup,
        )

        run_test(
            "17 - Recovery after failure",
            test_recovery,
        )

    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    print(f"Total tests: {passed + failed}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    print("=" * 60)

    if failed:

        logger.error(
            "Checkpoint reliability tests failed."
        )

        return 1

    logger.info(
        "Checkpoint reliability tests completed successfully."
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())