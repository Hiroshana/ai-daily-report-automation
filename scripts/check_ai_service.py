import logging

from app.core.logging_config import setup_logging
from app.services.ai_service import AIService, AIServiceError

logger = logging.getLogger(__name__)


def main() -> int:
    """Test the AI service independently."""

    setup_logging()

    logger.info("AI service test started.")

    headers = [
        "Product Name",
        "Product Id",
        "Price",
    ]

    rows = [
        ["Laptop", "P001", 1500],
        ["Monitor", "P002", 350],
        ["Keyboard", "P003", 90],
    ]

    try:
        service = AIService()

        result = service.summarize(
            headers=headers,
            rows=rows,
        )

        print("=" * 50)
        print("AI SERVICE CHECK")
        print("=" * 50)

        print(f"Provider: {result.provider}")
        print(f"Model: {result.model}")
        print(f"Duration: {result.duration_seconds} seconds")

        print(f"Input tokens: {result.input_tokens}")
        print(f"Output tokens: {result.output_tokens}")
        print(f"Total tokens: {result.total_tokens}")

        print("\nGenerated summary:")
        print("-" * 50)
        print(result.summary)
        print("=" * 50)

        logger.info("AI service test successful.")

        return 0

    except AIServiceError as exc:
        logger.error(
            "AI service test failed: %s",
            exc,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
