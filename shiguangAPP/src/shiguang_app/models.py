"""Dataclasses for the ETF tracker."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class ETFMentionEvent:
    """An ETF-related intel/news item from Shiguang."""

    source: str
    source_item_id: str
    title: str
    content: str
    category_key: str
    published_at: str
    url: str
    matched_etf_code: str
    matched_etf_name: str
    matched_category: str
    positive_score: int
    negative_score: int
    net_score: int
    signal_hint: str


@dataclass(slots=True)
class NationalTeamSignal:
    """Derived national team behavior signal."""

    signal_date: str
    signal_type: str
    etf_code: str
    etf_name: str
    etf_category: str
    signal_strength: float
    positive_score: int
    negative_score: int
    mention_count: int
    pattern_description: str
    is_active: bool = True

