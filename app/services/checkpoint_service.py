import json
import logging
import os
import tempfile

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from app.core.config import BASE_DIR

logger = logging.getLogger(__name__)


class CheckpointServiceError(Exception):
    """Raised when a checkpoint operation fails."""


@dataclass(frozen=True)
class Checkpoint:
    """Represents the last successfully processed position."""

    version: int = 1
    processed_rows: int = 0
    updated_at: str | None = None


class CheckpointService:
    """Manages persistent report processing checkpoints."""

    VERSION = 1

    def __init__(self, file_path: Path | None = None):
        self.file_path = (
            Path(file_path)
            if file_path is not None
            else BASE_DIR / "data" / "checkpoint.json"
        )

        logger.info("Checkpoint service initialised.")

    @staticmethod
    def _validate_row_count(processed_rows: int) -> None:
        """Validate the number of processed data rows."""

        if type(processed_rows) is not int:
            raise CheckpointServiceError("Processed row count must be an integer.")

        if processed_rows < 0:
            raise CheckpointServiceError("Processed row count cannot be negative.")

    def load(self) -> Checkpoint:
        """Load and validate the saved checkpoint."""

        try:
            content = self.file_path.read_text(encoding="utf-8")

        except FileNotFoundError:
            logger.info("Checkpoint file not found. " "Returning initial checkpoint.")

            return Checkpoint()

        except (OSError, UnicodeError) as exc:
            logger.error(
                "Checkpoint read failed. Error type: %s",
                type(exc).__name__,
            )

            raise CheckpointServiceError("Unable to read checkpoint.") from None

        try:
            data = json.loads(content)

            if not isinstance(data, dict):
                raise ValueError("Invalid checkpoint structure.")

            version = data["version"]
            processed_rows = data["processed_rows"]
            updated_at = data["updated_at"]

            if type(version) is not int or version != self.VERSION:
                raise ValueError("Unsupported checkpoint version.")

            self._validate_row_count(processed_rows)

            if not isinstance(updated_at, str):
                raise ValueError("Invalid checkpoint timestamp.")

            timestamp = datetime.fromisoformat(updated_at)

            if timestamp.utcoffset() != timezone.utc.utcoffset(None):
                raise ValueError("Checkpoint timestamp must use UTC.")

            checkpoint = Checkpoint(
                version=version,
                processed_rows=processed_rows,
                updated_at=updated_at,
            )

        except (
            ValueError,
            KeyError,
            TypeError,
            CheckpointServiceError,
        ):
            logger.error("Checkpoint validation failed.")

            raise CheckpointServiceError(
                "Checkpoint file is invalid or corrupted."
            ) from None

        logger.info(
            "Checkpoint loaded. Processed rows: %s",
            checkpoint.processed_rows,
        )

        return checkpoint

    def save(self, processed_rows: int) -> Checkpoint:
        """Persist a checkpoint using atomic file replacement."""

        self._validate_row_count(processed_rows)

        current = self.load()

        if processed_rows < current.processed_rows:
            raise CheckpointServiceError("Checkpoint cannot move backwards.")

        checkpoint = Checkpoint(
            version=self.VERSION,
            processed_rows=processed_rows,
            updated_at=datetime.now(timezone.utc).isoformat(),
        )

        data = {
            "version": checkpoint.version,
            "processed_rows": checkpoint.processed_rows,
            "updated_at": checkpoint.updated_at,
        }

        temporary_path = None

        try:
            self.file_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.file_path.parent,
                prefix=".checkpoint-",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:

                temporary_path = Path(temporary_file.name)

                json.dump(
                    data,
                    temporary_file,
                    indent=4,
                )

                temporary_file.write("\n")
                temporary_file.flush()

                os.fsync(temporary_file.fileno())

            os.replace(
                temporary_path,
                self.file_path,
            )

        except OSError as exc:
            logger.error(
                "Checkpoint save failed. Error type: %s",
                type(exc).__name__,
            )

            raise CheckpointServiceError("Unable to save checkpoint.") from None

        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    logger.warning("Unable to remove temporary checkpoint file.")

        logger.info(
            "Checkpoint saved. Processed rows: %s",
            checkpoint.processed_rows,
        )

        return checkpoint

    def get_new_rows(
        self,
        rows: list[list],
    ) -> list[list]:
        """Return data rows after the saved checkpoint."""

        checkpoint = self.load()

        if checkpoint.processed_rows > len(rows):
            logger.error("Checkpoint exceeds available spreadsheet rows.")

            raise CheckpointServiceError(
                "Spreadsheet row count is lower than the checkpoint."
            )

        new_rows = rows[checkpoint.processed_rows :]

        logger.info(
            "Row selection completed. Total rows: %s, New rows: %s",
            len(rows),
            len(new_rows),
        )

        return new_rows
