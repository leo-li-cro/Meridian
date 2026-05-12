import asyncio
import os

from dotenv import load_dotenv

from backend.services.pipeline import run_pipeline

load_dotenv(override=True)


async def async_main() -> None:
    """CLI entry: run the same pipeline as the FastAPI backend (prints progress to stdout)."""
    sector = os.getenv("PIPELINE_SECTOR", "quantum computing")
    notes = os.getenv("PIPELINE_NOTES")

    async def _print_update(_job_id: str, payload: dict) -> None:
        print(payload)

    await run_pipeline(
        "cli",
        {"sector": sector, "notes": notes},
        _print_update,
    )


def main() -> None:
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
