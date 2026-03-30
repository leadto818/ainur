"""SQLite helpers for the ETF tracker."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from .config import CORE_ETFS
from .models import ETFMentionEvent
from .models import NationalTeamSignal


class ETFTrackerDatabase:
    """Simple SQLite wrapper."""

    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS etf_metadata (
                    etf_code TEXT PRIMARY KEY,
                    etf_name TEXT NOT NULL,
                    etf_category TEXT NOT NULL,
                    tracking_index TEXT,
                    is_core_etf INTEGER DEFAULT 1
                );

                CREATE TABLE IF NOT EXISTS etf_intel_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    source_item_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    category_key TEXT,
                    published_at TEXT,
                    url TEXT,
                    matched_etf_code TEXT NOT NULL,
                    matched_etf_name TEXT NOT NULL,
                    matched_category TEXT NOT NULL,
                    positive_score INTEGER DEFAULT 0,
                    negative_score INTEGER DEFAULT 0,
                    net_score INTEGER DEFAULT 0,
                    signal_hint TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(source, source_item_id, matched_etf_code)
                );

                CREATE INDEX IF NOT EXISTS idx_etf_intel_event_date
                ON etf_intel_events(matched_etf_code, published_at);

                CREATE TABLE IF NOT EXISTS etf_daily_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    etf_code TEXT NOT NULL,
                    etf_name TEXT NOT NULL,
                    trade_date TEXT NOT NULL,
                    net_inflow REAL,
                    net_inflow_amount REAL,
                    turnover_amount REAL,
                    total_shares REAL,
                    shares_change REAL,
                    mention_count INTEGER DEFAULT 0,
                    positive_score INTEGER DEFAULT 0,
                    negative_score INTEGER DEFAULT 0,
                    net_score INTEGER DEFAULT 0,
                    data_source TEXT DEFAULT 'shiguang_marketintel',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(etf_code, trade_date)
                );

                CREATE INDEX IF NOT EXISTS idx_etf_daily_code_date
                ON etf_daily_data(etf_code, trade_date);

                CREATE TABLE IF NOT EXISTS national_team_signals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    signal_date TEXT NOT NULL,
                    signal_type TEXT NOT NULL,
                    etf_code TEXT NOT NULL,
                    etf_name TEXT NOT NULL,
                    etf_category TEXT NOT NULL,
                    signal_strength REAL NOT NULL,
                    positive_score INTEGER DEFAULT 0,
                    negative_score INTEGER DEFAULT 0,
                    mention_count INTEGER DEFAULT 0,
                    pattern_description TEXT,
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(signal_date, signal_type, etf_code)
                );
                """
            )
            for etf in CORE_ETFS:
                conn.execute(
                    """
                    INSERT INTO etf_metadata(etf_code, etf_name, etf_category, tracking_index, is_core_etf)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(etf_code) DO UPDATE SET
                        etf_name=excluded.etf_name,
                        etf_category=excluded.etf_category,
                        tracking_index=excluded.tracking_index,
                        is_core_etf=excluded.is_core_etf
                    """,
                    (etf.code, etf.name, etf.category, etf.tracking_index, int(etf.is_core)),
                )

    def upsert_events(self, events: list[ETFMentionEvent]) -> int:
        inserted = 0
        with self.connect() as conn:
            for event in events:
                cursor = conn.execute(
                    """
                    INSERT OR IGNORE INTO etf_intel_events(
                        source, source_item_id, title, content, category_key, published_at, url,
                        matched_etf_code, matched_etf_name, matched_category,
                        positive_score, negative_score, net_score, signal_hint
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        event.source,
                        event.source_item_id,
                        event.title,
                        event.content,
                        event.category_key,
                        event.published_at,
                        event.url,
                        event.matched_etf_code,
                        event.matched_etf_name,
                        event.matched_category,
                        event.positive_score,
                        event.negative_score,
                        event.net_score,
                        event.signal_hint,
                    ),
                )
                inserted += int(cursor.rowcount > 0)
        return inserted

    def rebuild_daily_aggregates(self) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM etf_daily_data")
            conn.execute(
                """
                INSERT INTO etf_daily_data(
                    etf_code, etf_name, trade_date,
                    mention_count, positive_score, negative_score, net_score, data_source
                )
                SELECT
                    matched_etf_code,
                    matched_etf_name,
                    substr(coalesce(published_at, date('now')), 1, 10) AS trade_date,
                    COUNT(*) AS mention_count,
                    SUM(positive_score) AS positive_score,
                    SUM(negative_score) AS negative_score,
                    SUM(net_score) AS net_score,
                    'shiguang_marketintel'
                FROM etf_intel_events
                GROUP BY matched_etf_code, matched_etf_name, substr(coalesce(published_at, date('now')), 1, 10)
                """
            )

    def replace_signals(self, signals: list[NationalTeamSignal]) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM national_team_signals")
            for signal in signals:
                conn.execute(
                    """
                    INSERT INTO national_team_signals(
                        signal_date, signal_type, etf_code, etf_name, etf_category,
                        signal_strength, positive_score, negative_score, mention_count,
                        pattern_description, is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        signal.signal_date,
                        signal.signal_type,
                        signal.etf_code,
                        signal.etf_name,
                        signal.etf_category,
                        signal.signal_strength,
                        signal.positive_score,
                        signal.negative_score,
                        signal.mention_count,
                        signal.pattern_description,
                        int(signal.is_active),
                    ),
                )

    def fetch_dashboard_payload(self) -> dict[str, Any]:
        with self.connect() as conn:
            etfs = [dict(row) for row in conn.execute("SELECT * FROM etf_metadata ORDER BY etf_category, etf_code")]
            daily = [
                dict(row)
                for row in conn.execute(
                    """
                    SELECT * FROM etf_daily_data
                    ORDER BY trade_date DESC, net_score DESC, positive_score DESC
                    LIMIT 200
                    """
                )
            ]
            events = [
                dict(row)
                for row in conn.execute(
                    """
                    SELECT * FROM etf_intel_events
                    ORDER BY published_at DESC, id DESC
                    LIMIT 100
                    """
                )
            ]
            signals = [
                dict(row)
                for row in conn.execute(
                    """
                    SELECT * FROM national_team_signals
                    ORDER BY signal_date DESC, signal_strength DESC
                    LIMIT 100
                    """
                )
            ]
        return {
            "etfs": etfs,
            "daily": daily,
            "events": events,
            "signals": signals,
        }

