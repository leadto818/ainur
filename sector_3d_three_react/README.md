# 3 月板块 3D 星空图

`Three.js + React` 版本的 A 股板块三维动态可视化原型，使用 `shiguang.cn/api/v1` 的题材日线数据，重点展示 2026 年 3 月主线题材的轮动轨迹、空间位置和强弱变化。

## 项目描述

- 技术方案：`Three.js + React + Vite`
- 当前数据周期：`2026-03`
- 当前展示模式：题材日线 3D 星空图
- 当前核心能力：
  - 主线题材轮动轨迹
  - 可见坐标轴和刻度
  - 粗细管线式轨迹
  - hover 详情和题材聚焦

## 数据源

- `http://www.shiguang.cn/api/v1/themes/hot`
- 当前使用 `2026-03` 的日线数据
- 本地缓存文件：`public/data/march-2026-themes.json`

## 坐标映射

- X 轴：题材热度 `heat_score`
- Y 轴：延续性 `continuity_score`
- Z 轴：3 月交易日时间推进
- 点大小：当日排名靠前程度
- 轨迹管线：同一题材在 3 月中的轮动路径
- 轨迹粗细：当前先用月内平均热度做代理值

## 启动

```bash
npm install
npm run dev
```

默认本地地址：

- [http://127.0.0.1:13840](http://127.0.0.1:13840)

## 刷新 3 月数据

```bash
npm run refresh:data
```

## 说明

公开 `shiguang.cn/api/v1` 当前未验证到可靠的分钟级板块接口，也还没有稳定确认到题材级成交金额接口，所以本版本先选择“3 月日线题材热度轨迹”作为短期可视化底座，并用平均热度代理轨迹粗细。

## 给 Engineer

- 数据需求文档：[docs/shiguang_data_requirements.md](/Users/yannian/ainur/sector_3d_three_react/docs/shiguang_data_requirements.md)
- 迭代建议文档：[docs/engineer_improvement_roadmap.md](/Users/yannian/ainur/sector_3d_three_react/docs/engineer_improvement_roadmap.md)
