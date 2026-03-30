import { useEffect, useMemo, useState } from "react";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, Line, Html, Stars } from "@react-three/drei";
import * as THREE from "three";

const INDUSTRY_COLORS = [
  "#ff8a5b",
  "#6dd3ce",
  "#ffd166",
  "#8ecae6",
  "#f28482",
  "#90be6d",
  "#c77dff",
  "#43aa8b",
  "#f9c74f",
  "#577590",
  "#ff4d6d",
  "#4cc9f0"
];

function normalize(value, min, max, targetMin, targetMax) {
  if (max === min) return (targetMin + targetMax) / 2;
  const ratio = (value - min) / (max - min);
  return targetMin + ratio * (targetMax - targetMin);
}

function transformDataset(raw) {
  const days = raw.days ?? [];
  const stats = {
    minHeat: Infinity,
    maxHeat: -Infinity,
    minContinuity: Infinity,
    maxContinuity: -Infinity
  };

  const themeMeta = new Map();
  days.forEach((day) => {
    day.items.forEach((item) => {
      stats.minHeat = Math.min(stats.minHeat, item.heat_score);
      stats.maxHeat = Math.max(stats.maxHeat, item.heat_score);
      stats.minContinuity = Math.min(stats.minContinuity, item.continuity_score);
      stats.maxContinuity = Math.max(stats.maxContinuity, item.continuity_score);
      if (!themeMeta.has(item.theme)) {
        themeMeta.set(item.theme, {
          color: INDUSTRY_COLORS[themeMeta.size % INDUSTRY_COLORS.length]
        });
      }
    });
  });

  const transformedDays = days.map((day, dayIndex) => ({
    date: day.date,
    index: dayIndex,
    points: day.items.map((item, rank) => {
      const x = normalize(item.heat_score, stats.minHeat, stats.maxHeat, -12, 12);
      const y = normalize(item.continuity_score, stats.minContinuity, stats.maxContinuity, -8, 8);
      const z = normalize(dayIndex, 0, Math.max(1, days.length - 1), -12, 12);
      const size = normalize(12 - rank, 0, 12, 0.42, 1.32);
      return {
        ...item,
        date: day.date,
        rank: rank + 1,
        position: [x, y, z],
        size,
        color: themeMeta.get(item.theme).color
      };
    })
  }));

  const themePaths = Array.from(themeMeta.keys())
    .map((theme) => {
      const path = [];
      const daily = [];
      transformedDays.forEach((day) => {
        const point = day.points.find((entry) => entry.theme === theme);
        if (point) {
          path.push(point.position);
          daily.push(point);
        }
      });
      return {
        theme,
        color: themeMeta.get(theme).color,
        path,
        daily,
        avgHeat: daily.reduce((sum, item) => sum + item.heat_score, 0) / Math.max(1, daily.length),
        avgContinuity: daily.reduce((sum, item) => sum + item.continuity_score, 0) / Math.max(1, daily.length)
      };
    })
    .filter((entry) => entry.path.length >= 2);

  const heatMin = Math.min(...themePaths.map((item) => item.avgHeat));
  const heatMax = Math.max(...themePaths.map((item) => item.avgHeat));

  themePaths.forEach((item) => {
    item.flowWidth = normalize(item.avgHeat, heatMin, heatMax, 0.04, 0.17);
  });

  const defaultVisibleThemes = themePaths
    .slice()
    .sort((a, b) => b.avgHeat - a.avgHeat || b.daily.length - a.daily.length)
    .slice(0, 10)
    .map((item) => item.theme);

  return {
    days: transformedDays,
    themePaths,
    themeCount: themeMeta.size,
    visibleThemes: new Set(defaultVisibleThemes)
  };
}

function AxisLabel({ position, children }) {
  return (
    <Html position={position} center distanceFactor={12}>
      <div className="axis-label">{children}</div>
    </Html>
  );
}

function AxisSystem() {
  const xTicks = [-12, -6, 0, 6, 12];
  const yTicks = [-8, -4, 0, 4, 8];
  const zTicks = [-12, -6, 0, 6, 12];

  return (
    <group>
      <Line points={[[-13, -8.5, -12], [13, -8.5, -12]]} color="#68c7ff" lineWidth={1.4} />
      <Line points={[[-12, -9, -12], [-12, 9, -12]]} color="#8ef7a6" lineWidth={1.4} />
      <Line points={[[-12, -8.5, -13], [-12, -8.5, 13]]} color="#ffb56d" lineWidth={1.4} />

      {xTicks.map((tick) => (
        <group key={`xt-${tick}`}>
          <Line points={[[tick, -8.9, -12], [tick, -8.1, -12]]} color="#68c7ff" lineWidth={1} />
          <AxisLabel position={[tick, -9.8, -12]}>{tick}</AxisLabel>
        </group>
      ))}
      {yTicks.map((tick) => (
        <group key={`yt-${tick}`}>
          <Line points={[[-12.4, tick, -12], [-11.6, tick, -12]]} color="#8ef7a6" lineWidth={1} />
          <AxisLabel position={[-13.3, tick, -12]}>{tick}</AxisLabel>
        </group>
      ))}
      {zTicks.map((tick) => (
        <group key={`zt-${tick}`}>
          <Line points={[[-12, -8.9, tick], [-12, -8.1, tick]]} color="#ffb56d" lineWidth={1} />
          <AxisLabel position={[-12, -9.8, tick]}>{tick}</AxisLabel>
        </group>
      ))}

      <AxisLabel position={[13.8, -8.5, -12]}>X 热度</AxisLabel>
      <AxisLabel position={[-12, 9.6, -12]}>Y 延续性</AxisLabel>
      <AxisLabel position={[-12, -8.5, 13.8]}>Z 时间</AxisLabel>
    </group>
  );
}

function FlowTube({ themePath, active }) {
  const curve = useMemo(
    () => new THREE.CatmullRomCurve3(themePath.path.map((point) => new THREE.Vector3(...point))),
    [themePath.path]
  );

  return (
    <mesh>
      <tubeGeometry
        args={[
          curve,
          Math.max(30, themePath.path.length * 10),
          active ? themePath.flowWidth * 1.45 : themePath.flowWidth,
          12,
          false
        ]}
      />
      <meshStandardMaterial
        color={themePath.color}
        emissive={themePath.color}
        emissiveIntensity={active ? 1.25 : 0.45}
        transparent
        opacity={active ? 0.92 : 0.38}
        roughness={0.32}
        metalness={0.18}
      />
    </mesh>
  );
}

function ThemePoint({ point, active, onHover, onSelect }) {
  return (
    <mesh
      position={point.position}
      scale={active ? point.size * 1.4 : point.size}
      onPointerOver={(event) => {
        event.stopPropagation();
        onHover(point);
      }}
      onPointerOut={(event) => {
        event.stopPropagation();
        onHover(null);
      }}
      onClick={(event) => {
        event.stopPropagation();
        onSelect(point);
      }}
    >
      <sphereGeometry args={[0.34, 24, 24]} />
      <meshStandardMaterial
        color={point.color}
        emissive={point.color}
        emissiveIntensity={active ? 1.0 : 0.4}
        roughness={0.22}
        metalness={0.18}
      />
    </mesh>
  );
}

function HoverCard({ point }) {
  if (!point) return null;
  return (
    <Html position={point.position} center distanceFactor={10}>
      <div className="hover-card">
        <div className="hover-title">{point.theme}</div>
        <div>日期 {point.date}</div>
        <div>热度 {point.heat_score.toFixed(2)}</div>
        <div>延续 {point.continuity_score.toFixed(2)}</div>
        <div>排名 #{point.rank}</div>
      </div>
    </Html>
  );
}

function Scene({ day, themePaths, selectedTheme, hoveredPoint, visibleThemes, onHover, onSelect }) {
  const filteredPaths = selectedTheme
    ? themePaths.filter((path) => path.theme === selectedTheme.theme)
    : themePaths.filter((path) => visibleThemes.has(path.theme));

  return (
    <>
      <color attach="background" args={["#050816"]} />
      <fog attach="fog" args={["#050816", 20, 40]} />
      <ambientLight intensity={0.82} />
      <directionalLight position={[6, 12, 8]} intensity={2.4} color="#fff4dc" />
      <pointLight position={[-8, -3, -10]} intensity={24} color="#2b4dff" />
      <Stars radius={82} depth={34} count={1600} factor={4} saturation={0} fade speed={0.8} />

      {filteredPaths.map((path) => (
        <FlowTube
          key={path.theme}
          themePath={path}
          active={selectedTheme ? path.theme === selectedTheme.theme : hoveredPoint?.theme === path.theme}
        />
      ))}

      {day.points.map((point) => (
        <ThemePoint
          key={`${day.date}-${point.theme}`}
          point={point}
          active={selectedTheme ? selectedTheme.theme === point.theme : hoveredPoint?.theme === point.theme}
          onHover={onHover}
          onSelect={onSelect}
        />
      ))}

      <HoverCard point={hoveredPoint} />
      <AxisSystem />
      <gridHelper args={[28, 14, "#24324d", "#121a2a"]} position={[0, -8.5, 0]} />
      <OrbitControls enablePan={false} minDistance={12} maxDistance={28} />
    </>
  );
}

export default function App() {
  const [dataset, setDataset] = useState(null);
  const [dayIndex, setDayIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [hoveredPoint, setHoveredPoint] = useState(null);
  const [selectedTheme, setSelectedTheme] = useState(null);

  useEffect(() => {
    fetch("/data/march-2026-themes.json")
      .then((response) => response.json())
      .then((raw) => {
        const transformed = transformDataset(raw);
        setDataset(transformed);
        setDayIndex(Math.max(0, transformed.days.length - 1));
      });
  }, []);

  useEffect(() => {
    if (!playing || !dataset) return undefined;
    const interval = window.setInterval(() => {
      setDayIndex((current) => (current >= dataset.days.length - 1 ? 0 : current + 1));
    }, 1400 / speed);
    return () => window.clearInterval(interval);
  }, [playing, speed, dataset]);

  const currentDay = dataset?.days?.[dayIndex];

  const selectedThemePath = useMemo(() => {
    if (!dataset || !selectedTheme) return null;
    return dataset.themePaths.find((path) => path.theme === selectedTheme.theme) ?? null;
  }, [dataset, selectedTheme]);

  if (!dataset || !currentDay) {
    return <div className="loading-shell">正在读取 2026 年 3 月 Shiguang 日线题材数据…</div>;
  }

  return (
    <div className="app-shell">
      <aside className="panel left-panel">
        <div className="eyebrow">Three.js + React</div>
        <h1>3 月板块 3D 星空图</h1>
        <p className="lede">
          使用 `shiguang.cn/api/v1/themes/hot` 的 2026 年 3 月日线数据，将题材热度、延续性与时间维度映射到三维空间，重点展示主线题材的轮动轨迹。
        </p>

        <div className="stat-grid">
          <div className="stat-card">
            <span>有效交易日</span>
            <strong>{dataset.days.length}</strong>
          </div>
          <div className="stat-card">
            <span>出现题材数</span>
            <strong>{dataset.themeCount}</strong>
          </div>
          <div className="stat-card">
            <span>当前日期</span>
            <strong>{currentDay.date}</strong>
          </div>
          <div className="stat-card">
            <span>显示主线数</span>
            <strong>{dataset.visibleThemes.size}</strong>
          </div>
        </div>

        <div className="controls">
          <button type="button" onClick={() => setPlaying((value) => !value)}>
            {playing ? "暂停" : "播放"}
          </button>
          <button type="button" onClick={() => setSelectedTheme(null)}>
            清除聚焦
          </button>
          <label>
            速度 {speed.toFixed(1)}x
            <input
              type="range"
              min="0.5"
              max="2"
              step="0.1"
              value={speed}
              onChange={(event) => setSpeed(Number(event.target.value))}
            />
          </label>
          <label>
            日期进度
            <input
              type="range"
              min="0"
              max={dataset.days.length - 1}
              step="1"
              value={dayIndex}
              onChange={(event) => setDayIndex(Number(event.target.value))}
            />
          </label>
        </div>

        <section className="theme-list">
          <div className="section-title">当日 Top 题材</div>
          {currentDay.points.slice(0, 8).map((point) => (
            <button
              className={`theme-chip ${selectedTheme?.theme === point.theme ? "active" : ""}`}
              key={`${currentDay.date}-${point.theme}`}
              type="button"
              onClick={() => setSelectedTheme(point)}
              style={{ "--chip-color": point.color }}
            >
              <span>{point.theme}</span>
              <small>热度 {point.heat_score.toFixed(1)}</small>
            </button>
          ))}
        </section>
      </aside>

      <main className="viewport">
        <Canvas camera={{ position: [0, 2, 18], fov: 50 }}>
          <Scene
            day={currentDay}
            themePaths={dataset.themePaths}
            selectedTheme={selectedTheme}
            hoveredPoint={hoveredPoint}
            visibleThemes={dataset.visibleThemes}
            onHover={setHoveredPoint}
            onSelect={setSelectedTheme}
          />
        </Canvas>
      </main>

      <aside className="panel right-panel">
        <div className="section-title">坐标解释</div>
        <ul className="meta-list">
          <li>X 轴：题材热度 `heat_score`</li>
          <li>Y 轴：延续性 `continuity_score`</li>
          <li>Z 轴：3 月交易日时间推进</li>
          <li>球体大小：当日排名靠前程度</li>
          <li>轨迹粗细：当前用 3 月平均热度做代理，越粗表示月内存在感越强</li>
          <li>轨迹管线：同一题材在 3 月中的轮动路径</li>
        </ul>

        <div className="section-title">聚焦题材</div>
        {selectedThemePath ? (
          <div className="detail-card">
            <div className="detail-title" style={{ color: selectedThemePath.color }}>
              {selectedThemePath.theme}
            </div>
            <div>出现天数 {selectedThemePath.daily.length}</div>
            <div>最新日期 {selectedThemePath.daily[selectedThemePath.daily.length - 1].date}</div>
            <div>最新热度 {selectedThemePath.daily[selectedThemePath.daily.length - 1].heat_score.toFixed(2)}</div>
            <div>最新延续 {selectedThemePath.daily[selectedThemePath.daily.length - 1].continuity_score.toFixed(2)}</div>
            <div>平均热度 {selectedThemePath.avgHeat.toFixed(2)}</div>
            <div>代理线宽 {selectedThemePath.flowWidth.toFixed(3)}</div>
          </div>
        ) : (
          <div className="empty-card">点击左侧题材或场景中的光点，可以聚焦对应轨迹。</div>
        )}

        <div className="section-title">Shiguang 数据源</div>
        <div className="empty-card">
          本地数据文件来自
          <code> /api/v1/themes/hot </code>
          的 2026 年 3 月日线抓取结果。
        </div>

        <div className="section-title">成交额说明</div>
        <div className="empty-card">
          目前公开 `shiguang.cn/api/v1` 未验证到稳定的题材级成交额接口，`theme/day/events` 实测返回空。
          所以这版先用“月内平均热度”代理轨迹粗细；后续如果拿到真实题材成交额字段，可以直接替换这一映射。
        </div>
      </aside>
    </div>
  );
}
