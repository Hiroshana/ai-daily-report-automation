import logging

from pathlib import Path
from tempfile import TemporaryDirectory

from app.core.logging_config import setup_logging

from app.services.checkpoint_service import (
    CheckpointService,
    CheckpointServiceError,
)


logger = logging.getLogger(__name__)


def main() -> int:

    setup_logging()

    logger.info("Checkpoint service test started.")

    try:
        with TemporaryDirectory() as directory:

            checkpoint_path = (
                Path(directory) / "checkpoint.json"
            )

            service = CheckpointService(
                file_path=checkpoint_path
            )

            print("=" * 55)
            print("CHECKPOINT SERVICE CHECK")
            print("=" * 55)

            # Test 1: Initial checkpoint
            initial = service.load()

            print("\nInitial checkpoint:")
            print(f"Version: {initial.version}")
            print(f"Processed rows: {initial.processed_rows}")
            print(f"Updated at: {initial.updated_at}")

            if initial.processed_rows != 0:
                raise CheckpointServiceError(
                    "Initial checkpoint test failed."
                )

            # Test 2: Save checkpoint
            saved = service.save(processed_rows=3)

            print("\nSaved checkpoint:")
            print(f"Processed rows: {saved.processed_rows}")
            print(f"Updated at: {saved.updated_at}")

            # Test 3: Reload checkpoint
            loaded = service.load()

            print("\nReloaded checkpoint:")
            print(f"Processed rows: {loaded.processed_rows}")

            if loaded != saved:
                raise CheckpointServiceError(
                    "Checkpoint persistence test failed."
                )

            # Test 4: Select new rows
            rows = [
                ["Laptop", "P001", 1500],
                ["Monitor", "P002", 350],
                ["Keyboard", "P003", 90],
                ["Mouse", "P004", 45],
                ["Printer", "P005", 250],
            ]

            new_rows = service.get_new_rows(rows)

            print("\nRow selection:")
            print(f"Total data rows: {len(rows)}")
            print(f"Processed rows: {loaded.processed_rows}")
            print(f"New rows: {len(new_rows)}")

            for row in new_rows:
                print(row)

            if new_rows != rows[3:]:
                raise CheckpointServiceError(
                    "New row selection test failed."
                )

            # Test 5: Advance checkpoint
            final = service.save(processed_rows=len(rows))

            print("\nFinal checkpoint:")
            print(f"Processed rows: {final.processed_rows}")

            # Test 6: No new records
            remaining = service.get_new_rows(rows)

            print(f"Remaining new rows: {len(remaining)}")

            if remaining:
                raise CheckpointServiceError(
                    "Empty batch test failed."
                )

            print("\nCheckpoint file content:")
            print(
                checkpoint_path.read_text(
                    encoding="utf-8"
                )
            )

            print("Checkpoint service test completed.")
            print("=" * 55)

        logger.info("Checkpoint service test successful.")

        return 0

    except CheckpointServiceError as exc:

        logger.error(
            "Checkpoint service test failed: %s",
            exc,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())