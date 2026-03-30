# 2026-03-30 - sector_3d_three_react upload

## Summary

- copied the local `windclaw` Three.js + React sector visualization prototype into repo path `sector_3d_three_react/`
- kept the Shiguang-backed March 2026 daily dataset and the fetch script
- preserved the upgraded visualization state with visible X/Y/Z axes and thick trajectory tubes
- added engineer-facing docs for Shiguang data requirements and next-step improvements

## Durable Notes

- current line thickness is still a proxy based on average theme heat because no stable public theme-level turnover endpoint has been verified on `shiguang.cn/api/v1`
- engineer handoff should prioritize a theme daily turnover endpoint with at least `date`, `theme`, and `turnover_amount`
- local app entry remains the Vite project under `sector_3d_three_react/`
