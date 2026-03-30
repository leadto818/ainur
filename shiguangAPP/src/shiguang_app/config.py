"""Static configuration for the ETF national team tracker."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ETFDefinition:
    """Tracked ETF metadata."""

    code: str
    name: str
    category: str
    tracking_index: str
    aliases: tuple[str, ...]
    is_core: bool = True


CORE_ETFS: tuple[ETFDefinition, ...] = (
    ETFDefinition(
        code="510300.SH",
        name="华泰柏瑞沪深300ETF",
        category="沪深300",
        tracking_index="沪深300",
        aliases=("510300", "华泰柏瑞沪深300ETF", "沪深300ETF", "沪深300", "300ETF"),
    ),
    ETFDefinition(
        code="159919.SZ",
        name="嘉实沪深300ETF",
        category="沪深300",
        tracking_index="沪深300",
        aliases=("159919", "嘉实沪深300ETF", "沪深300ETF", "沪深300", "300ETF"),
    ),
    ETFDefinition(
        code="510500.SH",
        name="南方中证500ETF",
        category="中证500",
        tracking_index="中证500",
        aliases=("510500", "南方中证500ETF", "中证500ETF", "中证500", "500ETF"),
    ),
    ETFDefinition(
        code="512500.SH",
        name="华夏中证500ETF",
        category="中证500",
        tracking_index="中证500",
        aliases=("512500", "华夏中证500ETF", "中证500ETF", "中证500", "500ETF"),
    ),
    ETFDefinition(
        code="159845.SZ",
        name="华夏中证1000ETF",
        category="中证1000",
        tracking_index="中证1000",
        aliases=("159845", "华夏中证1000ETF", "中证1000ETF", "中证1000", "1000ETF"),
    ),
    ETFDefinition(
        code="159915.SZ",
        name="易方达创业板ETF",
        category="创业板",
        tracking_index="创业板指",
        aliases=("159915", "易方达创业板ETF", "创业板ETF", "创业板", "创业板指"),
    ),
)

TRACKER_KEYWORDS: tuple[str, ...] = (
    "ETF",
    "宽基",
    "沪深300",
    "中证500",
    "中证1000",
    "创业板",
    "护盘",
    "中央汇金",
    "国家队",
)

POSITIVE_KEYWORDS: dict[str, int] = {
    "增持": 4,
    "加仓": 4,
    "净流入": 5,
    "买入": 3,
    "护盘": 5,
    "托底": 4,
    "放量": 2,
    "积极": 2,
    "提振": 2,
    "中央汇金": 6,
    "国家队": 6,
}

NEGATIVE_KEYWORDS: dict[str, int] = {
    "减持": 4,
    "净流出": 5,
    "赎回": 5,
    "撤退": 6,
    "卖出": 3,
    "回落": 2,
    "流出": 2,
}

SIGNAL_THRESHOLDS: dict[str, int] = {
    "放量买入": 14,
    "温和护盘": 8,
    "撤退信号": 10,
}

DEFAULT_DB_PATH = "shiguangAPP/data/etf_tracker.db"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 13839
DEFAULT_BASE_URL = "http://www.shiguang.cn/api/v1"

