"""CLI entrypoint for the ETF national team tracker."""

from __future__ import annotations

import argparse
from pathlib import Path

from .config import DEFAULT_BASE_URL
from .config import DEFAULT_DB_PATH
from .config import DEFAULT_HOST
from .config import DEFAULT_PORT
from .database import ETFTrackerDatabase
from .providers import ShiguangETFProvider
from .service import ETFTrackerService
from .web import run_server


ROOT_DIR = Path(__file__).resolve().parents[3]


def build_service(base_url: str, db_path: str) -> ETFTrackerService:
    """Construct the tracker service."""

    db = ETFTrackerDatabase(ROOT_DIR / db_path)
    provider = ShiguangETFProvider(base_url=base_url, timeout=20)
    return ETFTrackerService(db=db, provider=provider)


def parse_args() -> argparse.Namespace:
    """Parse CLI args."""

    parser = argparse.ArgumentParser(description="ETF national team tracker")
    parser.add_argument("--mode", choices=["update", "serve"], default="serve")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--db-path", default=DEFAULT_DB_PATH)
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--pages", type=int, default=3, help="How many Shiguang pages to scan per source")
    return parser.parse_args()


def main() -> int:
    """Run the tracker."""

    args = parse_args()
    service = build_service(args.base_url, args.db_path)
    result = service.update(pages=args.pages, page_size=50)
    print(
        f"update complete: fetched_events={result['fetched_events']} "
        f"inserted_events={result['inserted_events']} signals={result['signals']}"
    )
    if args.mode == "serve":
        run_server(service=service, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

