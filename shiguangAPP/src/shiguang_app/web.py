"""Local web server for the ETF national team tracker."""

from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from http.server import ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs
from urllib.parse import urlparse

from .service import ETFTrackerService


def _render_app(payload: dict[str, Any]) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>宽基 ETF 国家队行为跟踪系统</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg: #f4efe6;
      --ink: #1f1a17;
      --muted: #7a6758;
      --accent: #bf5b2c;
      --panel: rgba(255,255,255,0.82);
      --line: rgba(31,26,23,0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "PingFang SC", "Noto Serif SC", "Hiragino Sans GB", sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, rgba(232,194,149,.42), transparent 34%),
        radial-gradient(circle at bottom right, rgba(226,118,73,.18), transparent 28%),
        linear-gradient(180deg, #f8f3eb 0%, var(--bg) 100%);
    }}
    .wrap {{ max-width: 1280px; margin: 0 auto; padding: 28px 18px 56px; }}
    .hero {{
      display: grid;
      grid-template-columns: 1.3fr .9fr;
      gap: 16px;
      align-items: stretch;
    }}
    .card {{
      background: var(--panel);
      backdrop-filter: blur(10px);
      border: 1px solid var(--line);
      border-radius: 22px;
      padding: 20px;
      box-shadow: 0 20px 50px rgba(116, 83, 59, 0.08);
    }}
    .kicker {{ color: var(--accent); font-size: 12px; letter-spacing: .12em; text-transform: uppercase; }}
    h1 {{ margin: 8px 0 10px; font-size: clamp(28px, 4.6vw, 54px); line-height: 1.04; }}
    .sub {{ color: var(--muted); margin: 0; line-height: 1.6; }}
    .stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 18px; }}
    .stat {{ background: rgba(255,255,255,.68); border: 1px solid var(--line); border-radius: 16px; padding: 14px; }}
    .stat b {{ display: block; margin-top: 8px; font-size: 28px; }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; }}
    .section-title {{ margin: 0 0 12px; font-size: 18px; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ text-align: left; padding: 10px 8px; border-bottom: 1px solid var(--line); font-size: 14px; vertical-align: top; }}
    th {{ color: var(--muted); font-weight: 600; }}
    .pill {{ display: inline-flex; padding: 4px 10px; border-radius: 999px; font-size: 12px; }}
    .positive {{ background: rgba(25, 135, 84, .12); color: #11643e; }}
    .negative {{ background: rgba(196, 42, 42, .12); color: #9a2424; }}
    .neutral {{ background: rgba(191, 91, 44, .12); color: var(--accent); }}
    .footer {{ margin-top: 18px; color: var(--muted); font-size: 13px; }}
    .toolbar {{ display: flex; gap: 10px; align-items: center; margin-top: 12px; }}
    .toolbar a {{ color: var(--accent); text-decoration: none; font-weight: 600; }}
    @media (max-width: 980px) {{
      .hero, .grid, .stats {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <div class="card">
        <div class="kicker">Shiguang.cn Data</div>
        <h1>宽基 ETF 国家队行为跟踪系统</h1>
        <p class="sub">当前版本基于 Shiguang 公共资讯流构建，聚焦沪深300、中证500、中证1000、创业板四条宽基主线，做本地结构化存储、规则识别和信号可视化。</p>
        <div class="stats" id="stats"></div>
        <div class="toolbar">
          <a href="/api/dashboard">查看 JSON</a>
          <a href="/refresh">刷新数据</a>
        </div>
      </div>
      <div class="card">
        <h3 class="section-title">方法说明</h3>
        <p class="sub">公开 `api/v1` 暂未发现可直接返回 ETF 净流入/份额变化的专用接口，因此当前信号采用“ETF 提及强度 + 护盘/增持/流出语义”做代理识别。后续如果你提供隐藏 ETF 接口，只需要替换 provider。</p>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <h3 class="section-title">ETF 强度看板</h3>
        <div id="bar-chart" style="height:420px;"></div>
      </div>
      <div class="card">
        <h3 class="section-title">国家队信号时间线</h3>
        <div id="timeline-chart" style="height:420px;"></div>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <h3 class="section-title">核心 ETF 日度聚合</h3>
        <div id="daily-table"></div>
      </div>
      <div class="card">
        <h3 class="section-title">近期资讯事件</h3>
        <div id="event-table"></div>
      </div>
    </div>
    <p class="footer">本地 SQLite 持久化，页面服务为本地只读视图。</p>
  </div>
  <script>
    const payload = {json.dumps(payload, ensure_ascii=False)};
    const daily = payload.daily || [];
    const signals = payload.signals || [];
    const events = payload.events || [];

    const latestByEtf = new Map();
    for (const row of daily) {{
      if (!latestByEtf.has(row.etf_code)) latestByEtf.set(row.etf_code, row);
    }}
    const latestRows = Array.from(latestByEtf.values());
    const positiveSignalCount = signals.filter(s => s.signal_type !== "撤退信号").length;
    const stats = [
      ["覆盖 ETF", payload.etfs.length],
      ["聚合日记录", daily.length],
      ["活跃信号", signals.length],
      ["正向信号", positiveSignalCount],
    ];
    document.getElementById("stats").innerHTML = stats.map(([label, value]) => `
      <div class="stat"><span>${{label}}</span><b>${{value}}</b></div>
    `).join("");

    Plotly.newPlot("bar-chart", [{{
      type: "bar",
      x: latestRows.map(r => r.etf_name),
      y: latestRows.map(r => r.net_score),
      text: latestRows.map(r => `提及:${{r.mention_count}} 正向:${{r.positive_score}} 负向:${{r.negative_score}}`),
      hovertemplate: "<b>%{{x}}</b><br>净强度:%{{y}}<br>%{{text}}<extra></extra>",
      marker: {{
        color: latestRows.map(r => r.net_score >= 0 ? "#c76837" : "#6d5b4d"),
        line: {{ color: "#8d6f59", width: 1 }}
      }}
    }}], {{
      margin: {{ l: 50, r: 20, t: 10, b: 90 }},
      yaxis: {{ title: "资讯净强度" }},
      xaxis: {{ tickangle: -18 }}
    }}, {{ displayModeBar: false }});

    Plotly.newPlot("timeline-chart", [
      {{
        type: "scatter",
        mode: "markers+lines",
        x: signals.map(s => s.signal_date),
        y: signals.map(s => s.signal_strength),
        text: signals.map(s => `${{s.etf_name}} / ${{s.signal_type}}`),
        hovertemplate: "<b>%{{text}}</b><br>信号强度:%{{y}}<extra></extra>",
        marker: {{
          size: 13,
          color: signals.map(s => s.signal_type === "撤退信号" ? "#8a2c2c" : "#bf5b2c")
        }},
        line: {{ color: "rgba(191,91,44,.35)", width: 2 }}
      }}
    ], {{
      margin: {{ l: 50, r: 20, t: 10, b: 50 }},
      yaxis: {{ title: "信号强度" }},
      xaxis: {{ title: "日期" }}
    }}, {{ displayModeBar: false }});

    const dailyRowsHtml = latestRows.map(row => `
      <tr>
        <td>${{row.etf_name}}</td>
        <td>${{row.trade_date}}</td>
        <td>${{row.mention_count}}</td>
        <td>${{row.positive_score}}</td>
        <td>${{row.negative_score}}</td>
        <td><span class="pill ${{row.net_score >= 0 ? "positive" : "negative"}}">${{row.net_score}}</span></td>
      </tr>
    `).join("");
    document.getElementById("daily-table").innerHTML = `
      <table>
        <thead><tr><th>ETF</th><th>日期</th><th>提及</th><th>正向</th><th>负向</th><th>净强度</th></tr></thead>
        <tbody>${{dailyRowsHtml || "<tr><td colspan='6'>暂无数据</td></tr>"}}</tbody>
      </table>
    `;

    const eventRowsHtml = events.slice(0, 12).map(item => `
      <tr>
        <td>${{item.published_at || "-"}}</td>
        <td>${{item.matched_etf_name}}</td>
        <td>${{item.title}}</td>
        <td><span class="pill ${{item.net_score > 0 ? "positive" : item.net_score < 0 ? "negative" : "neutral"}}">${{item.net_score}}</span></td>
      </tr>
    `).join("");
    document.getElementById("event-table").innerHTML = `
      <table>
        <thead><tr><th>时间</th><th>ETF</th><th>事件</th><th>分值</th></tr></thead>
        <tbody>${{eventRowsHtml || "<tr><td colspan='4'>暂无事件</td></tr>"}}</tbody>
      </table>
    `;
  </script>
</body>
</html>"""


class ETFTrackerHandler(BaseHTTPRequestHandler):
    """Serve the ETF tracker dashboard."""

    service: ETFTrackerService

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        return

    def _send(self, body: bytes, content_type: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in {"/", "/index.html"}:
            payload = self.service.dashboard_payload()
            self._send(_render_app(payload).encode("utf-8"), "text/html; charset=utf-8")
            return
        if parsed.path == "/api/dashboard":
            payload = self.service.dashboard_payload()
            self._send(json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"), "application/json; charset=utf-8")
            return
        if parsed.path == "/refresh":
            query = parse_qs(parsed.query)
            pages = int(query.get("pages", ["3"])[0])
            self.service.update(pages=pages, page_size=50)
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", "/")
            self.end_headers()
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Not found")


def run_server(service: ETFTrackerService, host: str, port: int) -> None:
    """Run the local dashboard server."""

    ETFTrackerHandler.service = service
    httpd = ThreadingHTTPServer((host, port), ETFTrackerHandler)
    print(f"ETF tracker running at http://{host}:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()

