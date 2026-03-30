"""Service layer for ETF tracking and signal generation."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from .config import CORE_ETFS
from .config import SIGNAL_THRESHOLDS
from .database import ETFTrackerDatabase
from .models import NationalTeamSignal
from .providers import ShiguangETFProvider


class NationalTeamDetector:
    """Derive rule-based national team signals from daily aggregates."""

    def detect(self, daily_rows: Iterable[dict]) -> list[NationalTeamSignal]:
        signals: list[NationalTeamSignal] = []
        grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for row in daily_rows:
            grouped[(row["etf_code"], row["trade_date"])].append(row)

        for etf in CORE_ETFS:
            rows = sorted(
                [item[0] for key, item in grouped.items() if key[0] == etf.code],
                key=lambda row: row["trade_date"],
            )
            if not rows:
                continue

            latest = rows[-1]
            mention_count = int(latest.get("mention_count") or 0)
            positive_score = int(latest.get("positive_score") or 0)
            negative_score = int(latest.get("negative_score") or 0)
            net_score = int(latest.get("net_score") or 0)
            recent_net_scores = [int(row.get("net_score") or 0) for row in rows[-3:]]

            if positive_score >= SIGNAL_THRESHOLDS["放量买入"]:
                signals.append(
                    NationalTeamSignal(
                        signal_date=latest["trade_date"],
                        signal_type="放量买入",
                        etf_code=etf.code,
                        etf_name=etf.name,
                        etf_category=etf.category,
                        signal_strength=min(100.0, positive_score * 4.5),
                        positive_score=positive_score,
                        negative_score=negative_score,
                        mention_count=mention_count,
                        pattern_description=f"{etf.category} 当日资讯强正向打分 {positive_score}，疑似出现放量增持/护盘。",
                    )
                )
            elif positive_score >= SIGNAL_THRESHOLDS["温和护盘"]:
                signals.append(
                    NationalTeamSignal(
                        signal_date=latest["trade_date"],
                        signal_type="温和护盘",
                        etf_code=etf.code,
                        etf_name=etf.name,
                        etf_category=etf.category,
                        signal_strength=min(100.0, positive_score * 6.0),
                        positive_score=positive_score,
                        negative_score=negative_score,
                        mention_count=mention_count,
                        pattern_description=f"{etf.category} 近端出现持续正向 ETF/护盘资讯，偏温和托底。",
                    )
                )

            if negative_score >= SIGNAL_THRESHOLDS["撤退信号"] or all(score < 0 for score in recent_net_scores if recent_net_scores):
                signals.append(
                    NationalTeamSignal(
                        signal_date=latest["trade_date"],
                        signal_type="撤退信号",
                        etf_code=etf.code,
                        etf_name=etf.name,
                        etf_category=etf.category,
                        signal_strength=min(100.0, max(negative_score, abs(net_score)) * 6.0),
                        positive_score=positive_score,
                        negative_score=negative_score,
                        mention_count=mention_count,
                        pattern_description=f"{etf.category} 负向资讯增强，需留意护盘退潮或资金撤退。",
                    )
                )

        return signals


class ETFTrackerService:
    """High-level orchestration for update and dashboard payloads."""

    def __init__(self, db: ETFTrackerDatabase, provider: ShiguangETFProvider):
        self.db = db
        self.provider = provider
        self.detector = NationalTeamDetector()

    def initialize(self) -> None:
        self.db.initialize()

    def update(self, pages: int = 3, page_size: int = 50) -> dict[str, int]:
        self.initialize()
        events = self.provider.fetch_recent_events(pages=pages, page_size=page_size)
        inserted = self.db.upsert_events(events)
        self.db.rebuild_daily_aggregates()
        payload = self.db.fetch_dashboard_payload()
        signals = self.detector.detect(payload["daily"])
        self.db.replace_signals(signals)
        return {
            "fetched_events": len(events),
            "inserted_events": inserted,
            "signals": len(signals),
        }

    def dashboard_payload(self) -> dict:
        self.initialize()
        return self.db.fetch_dashboard_payload()

