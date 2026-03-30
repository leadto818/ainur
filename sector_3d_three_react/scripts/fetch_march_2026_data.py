from __future__ import annotations

import json
import subprocess
from datetime import date
from datetime import timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public" / "data" / "march-2026-themes.json"


def fetch_day(ds: str) -> dict | None:
    raw = subprocess.check_output(
        [
            "curl",
            "-sS",
            f"http://www.shiguang.cn/api/v1/themes/hot?market=CN_A&date={ds}&page=1&page_size=12",
        ],
        text=True,
    )
    payload = json.loads(raw)
    if payload.get("code") != 0:
        return None
    items = (payload.get("data") or {}).get("items") or []
    return {"date": ds, "items": items}


def main() -> None:
    start = date(2026, 3, 1)
    end = date(2026, 3, 31)
    days = []
    current = start
    while current <= end:
      result = fetch_day(current.isoformat())
      if result:
          days.append(result)
      current += timedelta(days=1)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(
            {
                "source": "http://www.shiguang.cn/api/v1/themes/hot",
                "month": "2026-03",
                "days": days,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"wrote {len(days)} trading days to {OUTPUT}")


if __name__ == "__main__":
    main()
