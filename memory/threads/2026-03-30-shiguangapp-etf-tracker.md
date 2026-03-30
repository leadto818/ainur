# 2026-03-30 ShiguangAPP ETF Tracker

## Purpose

在 `ainur` 仓库内建立独立目录 `shiguangAPP/`，把“宽基 ETF 国家队行为跟踪系统”整理成可协同开发的小项目，供 engineer 后续继续接入真实 Shiguang ETF 数据接口。

## Work Performed

- 在仓库下新增 `shiguangAPP/`
- 放入独立 README、requirements、源码目录和接口需求文档
- 复制当前可运行的 MVP：
  - SQLite 存储
  - Shiguang 资讯抓取版 provider
  - 国家队信号识别
  - 本地 Dashboard
- 补充面向 Shiguang 的 ETF 接口需求文档，供外部对接使用

## Current Constraints

- 公开 `shiguang.cn/api/v1` 仍未验证到 ETF 专用净流入/份额接口
- 当前 `shiguangAPP` 仍是“资讯代理识别版”，不是最终真实资金流版

## Handoff Notes

- engineer 下一步应优先替换 `providers.py`
- 若 Shiguang 提供真实 ETF 接口，数据库字段和前端框架无需推翻，只需升级映射与算法
