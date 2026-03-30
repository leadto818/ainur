# Shiguang 数据需求

## 目标

为 `Three.js + React` 的板块 3D 星空图提供更清晰、可解释、可扩展的数据底座，优先满足：

- 2026 年 3 月及后续月份的日线题材轨迹展示
- 按题材成交金额绘制轨迹粗细
- 后续升级到分钟级短线轮动图

## 当前已接入接口

### 1. 题材热度日榜

- 路径：`GET /api/v1/themes/hot`
- 当前用途：
  - 读取 `theme`
  - 读取 `heat_score`
  - 读取 `continuity_score`
  - 按日期拼接同一题材在不同交易日的空间轨迹

### 当前最低必需字段

- `date`
- `theme`
- `heat_score`
- `continuity_score`
- `rank` 或可推导排序字段

## 当前最大缺口

现在公开接口可以支撑“热度轨迹图”，但还不能稳定支撑“成交金额粗细管线图”。

缺少的核心能力是：

- 题材级日成交金额
- 题材级分钟成交金额
- 题材级资金净流入或主力净额
- 题材和成分股之间的稳定映射

## 希望 Shiguang 提供的接口

### A. 题材日线资金接口

优先级：最高

建议路径：

- `GET /api/v1/theme/day/turnover`
- 或 `GET /api/v1/themes/day/turnover`

建议查询参数：

- `start=YYYY-MM-DD`
- `end=YYYY-MM-DD`
- `market=CN_A`
- `limit`
- `offset`

建议返回字段：

- `date`
- `theme_id`
- `theme`
- `turnover_amount`
- `turnover_ratio`
- `net_inflow_amount`
- `main_force_net_inflow`
- `volume`
- `rise_count`
- `fall_count`
- `leading_stocks`

字段说明：

- `turnover_amount`：题材对应成分股当日成交金额总和，单位建议统一为元
- `turnover_ratio`：题材成交金额占全市场成交金额比例
- `net_inflow_amount`：题材口径净流入金额
- `main_force_net_inflow`：主力净额，若有
- `leading_stocks`：可选，前 3 到 5 个核心股

当前前端使用方式：

- 用 `turnover_amount` 决定轨迹粗细
- 用 `net_inflow_amount` 决定轨迹颜色或亮度增强
- 用 `turnover_ratio` 做同月横向标准化

### B. 题材分钟资金接口

优先级：高

建议路径：

- `GET /api/v1/theme/minute/turnover`
- 或 `GET /api/v1/themes/minute/turnover`

建议查询参数：

- `date=YYYY-MM-DD`
- `start_time=09:30`
- `end_time=15:00`
- `interval=1m|5m`
- `market=CN_A`

建议返回字段：

- `datetime`
- `theme_id`
- `theme`
- `turnover_amount`
- `turnover_delta`
- `net_inflow_amount`
- `heat_score`
- `continuity_score`
- `rank`

当前前端使用方式：

- 生成分钟级星空图或盘中轮动轨迹
- 管线粗细随分钟成交金额实时跳动
- 可做“题材脉冲”和“日内切主线”动画

### C. 题材成分股映射接口

优先级：中高

建议路径：

- `GET /api/v1/theme/components`

建议查询参数：

- `theme_id`
- `theme`
- `date`

建议返回字段：

- `theme_id`
- `theme`
- `date`
- `stock_code`
- `stock_name`
- `weight`
- `turnover_amount`
- `contribution_score`

当前用途：

- 解释为什么某个题材突然变粗
- 点击题材时展示贡献最大的核心股
- 做题材内部结构拆解

### D. 题材事件接口

优先级：中

建议路径：

- `GET /api/v1/theme/day/events`

当前公开路径已探测到，但实测返回空结果。希望确认：

- 是否需要额外参数
- 是否需要授权
- 是否有实际可用数据

希望至少返回字段：

- `date`
- `theme`
- `event_type`
- `headline`
- `importance_score`
- `source`
- `related_stocks`

当前用途：

- 把资讯事件挂到轨迹节点上
- 在 3D 视图中做事件脉冲点

## 返回格式约定

建议统一采用：

```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "items": []
  }
}
```

建议统一规范：

- 金额字段统一单位为元
- 百分比字段使用小数或百分数时保持全接口一致
- 时间字段明确使用 `date` 或 `datetime`
- `theme_id` 尽量稳定，不要只返回中文名称

## 最低可用组合

如果要尽快把“粗细管线版”从代理值切到真实金额，最低只需要先给出这一个接口：

- `GET /api/v1/theme/day/turnover`

且至少返回：

- `date`
- `theme`
- `turnover_amount`

只要有这三个字段，前端就能立即把现在线宽从“平均热度代理”切换成“真实成交金额驱动”。

## 验收标准

- 能覆盖 2026-03-01 到 2026-03-31 的全部有效交易日
- 同一题材跨日期可稳定匹配，不因别名漂移丢轨迹
- 金额字段无空值或明确给出空值语义
- 单日题材数量与热榜接口口径大体匹配
- 接口响应可在 2 秒内返回 1 个月的数据
