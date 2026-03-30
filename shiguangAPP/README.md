# shiguangAPP

宽基 ETF 国家队行为跟踪系统。

当前版本是可协同开发的 MVP，目标是先把工程骨架、数据库、Shiguang provider、国家队信号识别和本地 Dashboard 放进 `ainur` 仓库，方便 engineer 继续接入真实 ETF 结构化接口。

## 当前能力

- 从 `http://www.shiguang.cn/api/v1/news` 与 `marketintel` 抓取 ETF/宽基/护盘相关资讯
- 本地 SQLite 持久化
- 宽基 ETF 元数据管理
- 基于资讯强度的国家队行为信号识别
- 本地网页 Dashboard
- 独立的 Shiguang ETF 接口需求文档

## 当前限制

Shiguang 公开 `api/v1` 目前未验证到可直接返回以下字段的 ETF 专用接口：

- `net_inflow`
- `turnover_amount`
- `shares_change`
- `net_subscription`

因此，这一版属于“资讯代理识别版”，不是最终的真实资金流版。

一旦 Shiguang 开放 ETF 结构化接口，只需要替换 `provider` 层和字段映射，不需要推翻数据库与前端。

## 目录

```text
shiguangAPP/
  README.md
  requirements.txt
  docs/
    shiguang_etf_api_requirements.md
  src/
    shiguang_app/
      __init__.py
      config.py
      models.py
      database.py
      providers.py
      service.py
      web.py
      main.py
```

## 运行

在仓库根目录执行：

```bash
python -m shiguangAPP.src.shiguang_app.main --mode serve
```

如果你使用项目虚拟环境，也可以：

```bash
./venv/bin/python -m shiguangAPP.src.shiguang_app.main --mode serve
```

默认地址：

- `http://127.0.0.1:13839`

## 更新数据但不启动网页

```bash
python -m shiguangAPP.src.shiguang_app.main --mode update
```

## 真实 ETF 接口接入点

建议 engineer 优先改这里：

- [providers.py](/Users/yannian/ainur/shiguangAPP/src/shiguang_app/providers.py)

如果 Shiguang 提供了如下接口：

- `/api/v1/etf/list`
- `/api/v1/etf/daily`
- `/api/v1/etf/intraday`
- `/api/v1/etf/events`

则后续工作主要是：

1. 把 `ShiguangETFProvider` 从资讯抓取版切换为结构化 ETF 数据版
2. 在 [database.py](/Users/yannian/ainur/shiguangAPP/src/shiguang_app/database.py) 中补齐真实流量字段入库
3. 在 [service.py](/Users/yannian/ainur/shiguangAPP/src/shiguang_app/service.py) 中升级国家队识别算法
4. 在 [web.py](/Users/yannian/ainur/shiguangAPP/src/shiguang_app/web.py) 中显示真实净流入/份额变化

