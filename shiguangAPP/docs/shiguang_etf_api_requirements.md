# Shiguang 宽基 ETF 数据接口对接需求文档

## 1. 文档目的

本文档用于和 `shiguang.cn` 对接宽基 ETF 国家队行为跟踪系统的数据接口。

当前本地应用已经完成：

- 本地 SQLite 存储
- ETF 元数据管理
- 国家队行为识别逻辑
- 本地网页 Dashboard 展示

目前缺失的是“可稳定消费的 ETF 结构化数据接口”。

现状说明：

- 截至 `2026-03-30`，公开 `http://www.shiguang.cn/api/v1` 中已验证接口主要覆盖：
  - `sentiment/*`
  - `leaders/top`
  - `themes/hot`
  - `marketintel`
  - `news`
  - `chat/query-context`
  - `router/*`
- 其中公开接口暂未发现可直接返回“宽基 ETF 净流入 / 成交额 / 份额变化 / 申赎”的专用结构化接口。
- `chat/query-context` 与 `router/*` 对 ETF 资金流问题当前不能稳定返回可用结构化结果。

因此，需要 Shiguang 补充或开放以下 ETF 数据接口。

## 2. 业务目标

系统希望跟踪以下宽基 ETF 的日度与盘中行为，并识别“国家队护盘/增持/撤退/风格切换”信号：

- 沪深 300 ETF
- 中证 500 ETF
- 中证 1000 ETF
- 创业板 ETF

核心需求不是单条新闻，而是“按 ETF / 按日期 / 按类别”可计算的数据。

## 3. 需要的核心数据

### 3.1 ETF 基础信息

至少包含：

- `etf_code`
- `etf_name`
- `etf_category`
- `tracking_index`
- `fund_manager`
- `exchange`
- `is_core_etf`

### 3.2 ETF 日度行为数据

每个 ETF、每个交易日建议至少返回：

- `trade_date`
- `etf_code`
- `etf_name`
- `net_inflow`
- `turnover_amount`
- `total_shares`
- `shares_change`
- `net_subscription`
- `premium_discount`
- `close_price`
- `pct_change`
- `data_source`
- `snapshot_time`

### 3.3 ETF 盘中快照数据

建议字段：

- `trade_date`
- `snapshot_time`
- `etf_code`
- `last_price`
- `turnover_amount_intraday`
- `net_inflow_intraday`
- `volume`
- `order_imbalance`

### 3.4 ETF 新闻 / 事件 / 国家队标签

建议字段：

- `id`
- `published_at`
- `title`
- `content`
- `related_etf_codes`
- `related_categories`
- `event_type`
- `sentiment_score`
- `national_team_hint`
- `source_url`

## 4. 建议开放的接口

### `GET /api/v1/etf/list`

返回 ETF 主数据。

### `GET /api/v1/etf/daily`

返回某日或区间 ETF 日度资金流与份额数据。

### `GET /api/v1/etf/intraday`

返回 ETF 盘中快照。

### `GET /api/v1/etf/events`

返回 ETF 相关新闻、事件和护盘标签。

### `GET /api/v1/etf/national-team-signals`

如果 Shiguang 内部已有聚合能力，最理想是直接提供该接口。

## 5. 返回格式要求

建议沿用现有 `api/v1` 风格：

```json
{
  "code": 0,
  "message": "ok",
  "trace_id": "tr_xxx",
  "data": {}
}
```

## 6. 最低可用接口组合

优先至少开放：

1. `GET /api/v1/etf/list`
2. `GET /api/v1/etf/daily`

有了这两个接口，本地系统就可以从“资讯代理版”升级为“真实资金流版”。

## 7. 本地系统接入点

接入真实 ETF 数据时，优先改这些文件：

- [providers.py](/Users/yannian/ainur/shiguangAPP/src/shiguang_app/providers.py)
- [database.py](/Users/yannian/ainur/shiguangAPP/src/shiguang_app/database.py)
- [service.py](/Users/yannian/ainur/shiguangAPP/src/shiguang_app/service.py)
- [web.py](/Users/yannian/ainur/shiguangAPP/src/shiguang_app/web.py)

