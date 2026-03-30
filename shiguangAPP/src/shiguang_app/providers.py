"""Shiguang-backed data providers for the ETF tracker."""

from __future__ import annotations

import json
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import Request
from urllib.request import urlopen

from .config import CORE_ETFS
from .config import NEGATIVE_KEYWORDS
from .config import POSITIVE_KEYWORDS
from .config import TRACKER_KEYWORDS
from .models import ETFMentionEvent


class ShiguangETFProvider:
    """Fetch ETF-related intel from public Shiguang APIs."""

    def __init__(self, base_url: str, timeout: int = 20):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _get_json(self, path: str, params: dict[str, int | str]) -> dict:
        query = urlencode(params)
        request = Request(
            f"{self.base_url}{path}?{query}",
            headers={
                "Accept": "application/json",
                "User-Agent": "etf-national-team-tracker/0.1",
            },
        )
        with urlopen(request, timeout=self.timeout) as response:  # noqa: S310
            return json.loads(response.read().decode("utf-8"))

    def _score_text(self, text: str) -> tuple[int, int]:
        positive = sum(weight for keyword, weight in POSITIVE_KEYWORDS.items() if keyword in text)
        negative = sum(weight for keyword, weight in NEGATIVE_KEYWORDS.items() if keyword in text)
        return positive, negative

    def _infer_published_at(self, item: dict) -> str:
        for key in ("published_at", "publish_time", "pub_time", "ctime", "created_at"):
            value = item.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _matches_tracker(self, text: str) -> bool:
        return any(keyword in text for keyword in TRACKER_KEYWORDS)

    def _extract_events_from_items(self, source: str, items: list[dict]) -> list[ETFMentionEvent]:
        events: list[ETFMentionEvent] = []
        for item in items:
            title = str(item.get("title") or "").strip()
            content = str(item.get("content") or item.get("summary") or "").strip()
            text = f"{title}\n{content}"
            if not text.strip() or not self._matches_tracker(text):
                continue

            positive_score, negative_score = self._score_text(text)
            if positive_score == 0 and negative_score == 0:
                continue

            for etf in CORE_ETFS:
                if any(alias in text for alias in etf.aliases):
                    hint = "positive" if positive_score > negative_score else "negative" if negative_score > positive_score else "neutral"
                    events.append(
                        ETFMentionEvent(
                            source=source,
                            source_item_id=str(item.get("id") or item.get("uuid") or title),
                            title=title,
                            content=content,
                            category_key=str(item.get("category_key") or ""),
                            published_at=self._infer_published_at(item),
                            url=str(item.get("url") or item.get("link") or ""),
                            matched_etf_code=etf.code,
                            matched_etf_name=etf.name,
                            matched_category=etf.category,
                            positive_score=positive_score,
                            negative_score=negative_score,
                            net_score=positive_score - negative_score,
                            signal_hint=hint,
                        )
                    )
        return events

    def fetch_recent_events(self, pages: int = 3, page_size: int = 50) -> list[ETFMentionEvent]:
        events: list[ETFMentionEvent] = []
        for page in range(1, pages + 1):
            for source, path in (("marketintel", "/marketintel"), ("news", "/news")):
                payload = self._get_json(path, {"page": page, "page_size": page_size})
                items = payload.get("data", {}).get("items", [])
                if isinstance(items, list):
                    events.extend(self._extract_events_from_items(source, items))
        return events

