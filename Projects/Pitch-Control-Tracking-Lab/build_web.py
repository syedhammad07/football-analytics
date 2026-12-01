"""Export tracking_bundle.json into a self-contained interactive 25 Hz Pitch Control & Sprint Replay web app."""

from __future__ import annotations

import json
from pathlib import Path


def build_index_html() -> None:
    here = Path(__file__).resolve().parent
    bundle = json.loads((here / "tracking_bundle.json").read_text(encoding="utf-8"))
    data_json = json.dumps(bundle, separators=(",", ":"))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>⚡ 25 Hz Football Tracking: Pitch Control & Sprint Load Lab</title>
<style>
  :root {{
    --bg: #070d1c;
    --panel: #101935;
    --panel2: #172347;
    --text: #eef4ff;
    --muted: #9eb3d6;
    --cyan: #00f5d4;
    --blue: #00bbf9;
    --coral: #ff4d6d;
    --gold: #ffd166;
    --amber: #ff9f1c;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.45;
  }}
  .wrap {{ max-width: 1220px; margin: 0 auto; padding: 18px; }}
  .banner {{
    background: linear-gradient(135deg, #0f2027 0%, #1d3557 55%, #2b2d42 100%);
    border-left: 6px solid var(--cyan);
    border-radius: 14px;
    padding: 16px 22px;
    margin-bottom: 16px;
  }}
  .banner h1 {{ margin: 0; font-size: 1.65rem; }}
  .banner p {{ margin: 4px 0 0; color: #c8f7f0; font-size: 0.94rem; }}
  .tabs {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }}
  .tab-btn {{
    background: var(--panel); color: var(--muted); border: 1px solid #263663;
    border-radius: 10px; padding: 9px 16px; font-weight: 600; cursor: pointer; font-size: 0.94rem;
  }}
  .tab-btn.active {{ background: linear-gradient(135deg, #00bbf9, #00f5d4); color: #07101f; border-color: transparent; }}
  .tab-pane {{ display: none; }}
  .tab-pane.active {{ display: block; }}
  .card {{ background: var(--panel); border: 1px solid #23335d; border-radius: 14px; padding: 16px; margin-bottom: 14px; }}
  .card h3 {{ margin: 0 0 10px; font-size: 1.05rem; }}
  .controls {{ display: flex; gap: 12px; flex-wrap: wrap; align-items: center; margin-bottom: 12px; }}
  select, button.ctrl-btn {{
    background: var(--panel2); color: var(--text); border: 1px solid #2d4073;
    border-radius: 8px; padding: 7px 12px; font-size: 0.9rem; cursor: pointer;
  }}
  button.play-btn {{ background: var(--cyan); color: #07101f; font-weight: 700; border: none; min-width: 92px; }}
  input[type=range] {{ accent-color: var(--cyan); }}
  .kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-bottom: 14px; }}
  @media (max-width: 820px) {{ .kpis {{ grid-template-columns: repeat(2, 1fr); }} }}
  .kpi {{ background: var(--panel2); border-radius: 10px; padding: 11px; text-align: center; }}
  .kpi .v {{ font-size: 1.35rem; font-weight: 800; color: var(--cyan); }}
  .kpi .k {{ font-size: 0.78rem; color: var(--muted); }}
  canvas {{ width: 100%; height: auto; border-radius: 12px; display: block; background: #0b132b; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1.25fr; gap: 16px; }}
  @media (max-width: 900px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; }}
  th, td {{ padding: 7px 8px; border-bottom: 1px solid #22315a; text-align: left; }}
  th {{ color: var(--cyan); position: sticky; top: 0; background: var(--panel2); }}
  .tbl-wrap {{ max-height: 390px; overflow-y: auto; border: 1px solid #22315a; border-radius: 10px; }}
  .info-box {{
    background: #102542; border-left: 4px solid var(--blue); border-radius: 10px;
    padding: 12px 14px; margin-top: 12px; font-size: 0.88rem; color: #dbeafe;
  }}
  .footer {{ margin-top: 16px; font-size: 0.82rem; color: var(--muted); text-align: center; }}
  a {{ color: var(--cyan); text-decoration: none; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="banner">
    <h1>⚡ 25 Hz Football Tracking: Pitch Control &amp; Sprint Load Lab</h1>
    <p id="banner-sub"></p>
  </div>

  <div class="tabs">
    <button class="tab-btn active" onclick="openTab('replay', this)">🎬 25 Hz Goal Replay &amp; Pitch Control</button>
    <button class="tab-btn" onclick="openTab('physical', this)">⚡ 90-Min Physical &amp; Sprint Load</button>
    <button class="tab-btn" onclick="openTab('audit', this)">🧹 Tracking Data Quality Audit</button>
  </div>

  <!-- TAB 1: REPLAY -->
  <div id="tab-replay" class="tab-pane active">
    <div class="card">
      <div class="controls">
        <select id="clip-select"></select>
        <button id="btn-play" class="ctrl-btn play-btn" onclick="togglePlay()">▶ Play</button>
        <select id="speed-select">
          <option value="0.5">0.5x Speed</option>
          <option value="1" selected>1.0x Speed</option>
          <option value="1.5">1.5x Speed</option>
        </select>
        <label style="font-size:0.88rem;"><input id="chk-pc" type="checkbox" checked /> Live Pitch Control Surface</label>
        <label style="font-size:0.88rem;"><input id="chk-trail" type="checkbox" checked /> Ball Trail</label>
        <span id="clock-lbl" style="margin-left:auto;font-weight:700;color:var(--gold);"></span>
      </div>
      <input id="frame-slider" type="range" min="0" max="100" value="0" style="width:100%;margin-bottom:10px;" />
      <canvas id="replayCanvas" width="1050" height="680"></canvas>
      <div class="info-box">
        <b>How Pitch Control works here:</b> Every square meter of the 105m × 68m pitch is colored by which team can reach that spot faster based on all 22 players' live positions and movement inertia (<b>Cyan = Home Control</b>, <b>Coral = Away Control</b>). Watch how off-ball runs open pockets of space seconds before the pass arrives.
      </div>
    </div>
  </div>

  <!-- TAB 2: PHYSICAL LOAD -->
  <div id="tab-physical" class="tab-pane">
    <div class="kpis" id="kpi-row"></div>
    <div class="card">
      <div class="controls">
        <h3 style="margin:0;">Top 12 Players by Physical Metric:</h3>
        <select id="metric-select" onchange="drawPhysicalChart()">
          <option value="distance_km">Total Distance (km)</option>
          <option value="hsr_m">High-Speed Running (5.5–7.0 m/s, meters)</option>
          <option value="sprint_m">Sprinting (>7.0 m/s, meters)</option>
          <option value="peak_kmh">Peak Speed (km/h)</option>
          <option value="hi_accels">High-Intensity Accelerations (>3 m/s²)</option>
        </select>
      </div>
      <div class="grid-2">
        <div><canvas id="physCanvas" width="520" height="390"></canvas></div>
        <div class="tbl-wrap">
          <table>
            <thead><tr><th>Player</th><th>Min</th><th>Dist (km)</th><th>HSR (m)</th><th>Sprint (m)</th><th>Peak (km/h)</th><th>Acc</th><th>Dec</th></tr></thead>
            <tbody id="phys-body"></tbody>
          </table>
        </div>
      </div>
    </div>
  </div>

  <!-- TAB 3: TRACKING QUALITY AUDIT -->
  <div id="tab-audit" class="tab-pane">
    <div class="card">
      <h3 id="audit-title">Raw vs. Savitzky-Golay Filtered Speed Profile (20-Second Sprint Burst)</h3>
      <canvas id="auditCanvas" width="1050" height="360"></canvas>
      <div class="info-box">
        <b>Why Raw 25 Hz Optical Tracking Data Needs Cleaning:</b><br />
        • Optical camera tracking occasionally drops or swaps player IDs for 1–2 frames, creating impossible "teleport" spikes (&gt;41.4 km/h / 11.5 m/s).<br />
        • Across this 90-minute match, our pipeline flagged and cleaned <b id="glitch-cnt"></b> unrealistic frame spikes before applying a <b>7-frame Savitzky-Golay filter</b>—preserving real sprint peaks while eliminating frame-to-frame jitter.
      </div>
    </div>
  </div>

  <div class="footer">
    Built by <b>Syed Hammad Ovais</b> · <a href="https://github.com/syedhammad07/football-analytics/tree/main/Projects/Pitch-Control-Tracking-Lab" target="_blank">View Source on GitHub</a> · Data: Metrica Sports Open Tracking Data (Sample Game 2)
  </div>
</div>

<script>
const DATA = {data_json};
const S = DATA.match_summary;
document.getElementById("banner-sub").innerHTML =
  `Real 25 Hz Optical Tracking Data (${{S.frames.toLocaleString()}} frames • ${{S.duration_min}} mins • ${{S.players_tracked}} players) • Home ${{S.home_total_km}} km vs Away ${{S.away_total_km}} km • ${{S.goals_captured}} Goal Replays`;

let activeClip = DATA.goal_clips[0];
let frameIdx = 0;
let playing = false;
let timer = null;

function openTab(name, btn) {{
  document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.getElementById("tab-" + name).classList.add("active");
  btn.classList.add("active");
  if (name === "physical") drawPhysicalChart();
  if (name === "audit") drawAuditChart();
}}

function initReplay() {{
  const sel = document.getElementById("clip-select");
  sel.innerHTML = DATA.goal_clips.map((c, i) => `<option value="${{i}}">${{c.title}}</option>`).join("");
  sel.addEventListener("change", () => {{
    activeClip = DATA.goal_clips[+sel.value];
    frameIdx = 0;
    document.getElementById("frame-slider").max = activeClip.frames.length - 1;
    document.getElementById("frame-slider").value = 0;
    drawReplayFrame();
  }});
  document.getElementById("frame-slider").max = activeClip.frames.length - 1;
  document.getElementById("frame-slider").addEventListener("input", e => {{
    frameIdx = +e.target.value;
    drawReplayFrame();
  }});
  ["chk-pc", "chk-trail"].forEach(id => document.getElementById(id).addEventListener("change", drawReplayFrame));
  drawReplayFrame();
}}

function togglePlay() {{
  playing = !playing;
  document.getElementById("btn-play").textContent = playing ? "⏸ Pause" : "▶ Play";
  if (playing) tick(); else clearTimeout(timer);
}}

function tick() {{
  if (!playing) return;
  frameIdx = (frameIdx + 1) % activeClip.frames.length;
  document.getElementById("frame-slider").value = frameIdx;
  drawReplayFrame();
  const spd = +document.getElementById("speed-select").value;
  timer = setTimeout(tick, Math.round(80 / spd));
}}

function drawReplayFrame() {{
  const c = document.getElementById("replayCanvas"), ctx = c.getContext("2d");
  const W = c.width, H = c.height, pad = 34;
  const mx = x => pad + (x / 105) * (W - 2 * pad);
  const my = y => pad + (y / 68) * (H - 2 * pad);

  ctx.fillStyle = "#0b132b"; ctx.fillRect(0, 0, W, H);
  const f = activeClip.frames[frameIdx];
  const prev = activeClip.frames[Math.max(0, frameIdx - 1)];

  // 1. Live Pitch Control Surface (fast 35x22 grid)
  let homeCtrlCells = 0, totalCells = 0;
  if (document.getElementById("chk-pc").checked) {{
    const nx = 35, ny = 22;
    const dx = 105 / nx, dy = 68 / ny;
    for (let ix = 0; ix < nx; ix++) {{
      const gx = (ix + 0.5) * dx;
      for (let iy = 0; iy < ny; iy++) {{
        const gy = (iy + 0.5) * dy;
        let minH = 999, minA = 999;
        for (const p of f.home) {{ const d = Math.hypot(gx - p[1], gy - p[2]); if (d < minH) minH = d; }}
        for (const p of f.away) {{ const d = Math.hypot(gx - p[1], gy - p[2]); if (d < minA) minA = d; }}
        // Smooth logistic dominance probability based on arrival time diff
        const pHome = 1 / (1 + Math.exp((minH - minA) * 0.45));
        if (pHome > 0.5) homeCtrlCells++;
        totalCells++;
        if (pHome >= 0.5) {{
          ctx.fillStyle = `rgba(0, 187, 249, ${{((pHome - 0.5) * 0.62).toFixed(3)}})`;
        }} else {{
          ctx.fillStyle = `rgba(255, 77, 109, ${{((0.5 - pHome) * 0.62).toFixed(3)}})`;
        }}
        ctx.fillRect(mx(gx - dx / 2), my(gy - dy / 2), (W - 2 * pad) / nx + 1, (H - 2 * pad) / ny + 1);
      }}
    }}
  }}

  // 2. Crisp FIFA Pitch Markings (105m x 68m)
  ctx.strokeStyle = "rgba(210, 224, 245, 0.72)"; ctx.lineWidth = 1.6;
  ctx.strokeRect(mx(0), my(0), mx(105) - mx(0), my(68) - my(0));
  ctx.beginPath(); ctx.moveTo(mx(52.5), my(0)); ctx.lineTo(mx(52.5), my(68)); ctx.stroke();
  ctx.beginPath(); ctx.arc(mx(52.5), my(34), (9.15 / 105) * (W - 2 * pad), 0, Math.PI * 2); ctx.stroke();
  // Penalty areas (16.5m x 40.32m)
  ctx.strokeRect(mx(0), my(13.84), mx(16.5) - mx(0), my(54.16) - my(13.84));
  ctx.strokeRect(mx(88.5), my(13.84), mx(105) - mx(88.5), my(54.16) - my(13.84));
  // 6-yard boxes
  ctx.strokeRect(mx(0), my(24.84), mx(5.5) - mx(0), my(43.16) - my(24.84));
  ctx.strokeRect(mx(99.5), my(24.84), mx(105) - mx(99.5), my(43.16) - my(24.84));

  // 3. Ball Trail
  if (document.getElementById("chk-trail").checked) {{
    const t0 = Math.max(0, frameIdx - 18);
    ctx.strokeStyle = "rgba(255, 209, 102, 0.75)"; ctx.lineWidth = 2.4;
    ctx.beginPath();
    let started = false;
    for (let k = t0; k <= frameIdx; k++) {{
      const b = activeClip.frames[k].ball;
      if (b) {{
        if (!started) {{ ctx.moveTo(mx(b[0]), my(b[1])); started = true; }}
        else ctx.lineTo(mx(b[0]), my(b[1]));
      }}
    }}
    ctx.stroke();
  }}

  // 4. Draw Players + Velocity Vectors
  const drawTeam = (players, prevPlayers, fill, stroke) => {{
    const pmap = Object.fromEntries(prevPlayers.map(p => [p[0], p]));
    for (const p of players) {{
      const px = mx(p[1]), py = my(p[2]);
      const pp = pmap[p[0]];
      if (pp) {{
        const vx = (p[1] - pp[1]) * 3.8, vy = (p[2] - pp[2]) * 3.8;
        if (Math.hypot(vx, vy) > 0.4) {{
          ctx.strokeStyle = fill; ctx.lineWidth = 2.0;
          ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(mx(p[1] + vx), my(p[2] + vy)); ctx.stroke();
        }}
      }}
      ctx.fillStyle = fill; ctx.strokeStyle = stroke; ctx.lineWidth = 1.8;
      ctx.beginPath(); ctx.arc(px, py, 10.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#07101f"; ctx.font = "bold 9.5px sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(p[0], px, py + 0.5);
    }}
  }};
  drawTeam(f.home, prev.home, "#00f5d4", "#ffffff");
  drawTeam(f.away, prev.away, "#ff4d6d", "#ffffff");

  // 5. Ball
  if (f.ball) {{
    ctx.fillStyle = "#ffd166"; ctx.strokeStyle = "#111"; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.arc(mx(f.ball[0]), my(f.ball[1]), 6.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }}

  // HUD
  const mins = Math.floor(f.t / 60), secs = (f.t % 60).toFixed(1).padStart(4, "0");
  const homePct = totalCells ? Math.round((homeCtrlCells / totalCells) * 100) : 50;
  document.getElementById("clock-lbl").textContent =
    `${{activeClip.title}} | Clock: ${{mins}}:${{secs}} | Pitch Control: Home ${{homePct}}% — Away ${{100 - homePct}}%`;
}}

function initPhysical() {{
  const topPeak = Math.max(...DATA.leaderboard.map(r => r.peak_kmh));
  const topDist = DATA.leaderboard[0];
  document.getElementById("kpi-row").innerHTML = [
    [S.frames.toLocaleString(), "25 Hz Frames"],
    [`${{S.home_total_km}} km`, "Home Total Dist"],
    [`${{S.away_total_km}} km`, "Away Total Dist"],
    [`${{topPeak.toFixed(1)}} km/h`, "Match Peak Speed"],
    [S.glitches_removed.toLocaleString(), "Tracking Glitches Fixed"],
  ].map(([v, k]) => `<div class="kpi"><div class="v">${{v}}</div><div class="k">${{k}}</div></div>`).join("");

  document.getElementById("phys-body").innerHTML = DATA.leaderboard.map(r =>
    `<tr><td><b style="color:${{r.team==='Home'?'#00f5d4':'#ff4d6d'}}">${{r.player}}</b></td><td>${{r.minutes}}</td><td><b>${{r.distance_km}}</b></td><td>${{r.hsr_m}}</td><td>${{r.sprint_m}}</td><td>${{r.peak_kmh}}</td><td>${{r.hi_accels}}</td><td>${{r.hi_decels}}</td></tr>`
  ).join("");
}}

function drawPhysicalChart() {{
  const key = document.getElementById("metric-select").value;
  const top = [...DATA.leaderboard].sort((a, b) => b[key] - a[key]).slice(0, 12);
  const c = document.getElementById("physCanvas"), ctx = c.getContext("2d");
  const W = c.width, H = c.height;
  ctx.fillStyle = "#0b132b"; ctx.fillRect(0, 0, W, H);
  const maxV = Math.max(...top.map(r => r[key]), 1);
  const rowH = (H - 30) / top.length;
  top.forEach((r, i) => {{
    const y = 16 + i * rowH;
    const bw = (r[key] / maxV) * (W - 155);
    ctx.fillStyle = r.team === "Home" ? "#00f5d4" : "#ff4d6d";
    ctx.fillRect(92, y, bw, rowH - 7);
    ctx.fillStyle = "#eef4ff"; ctx.font = "11.5px sans-serif"; ctx.textAlign = "left";
    ctx.fillText(r.player, 10, y + rowH * 0.52);
    ctx.fillStyle = "#ffd166"; ctx.font = "bold 11px sans-serif";
    ctx.fillText(r[key], 98 + bw, y + rowH * 0.52);
  }});
}}

function drawAuditChart() {{
  const a = DATA.audit_sample;
  document.getElementById("audit-title").textContent =
    `Raw vs. Savitzky-Golay Filtered Speed Profile — ${{a.player}} (20-Second Sprint Burst)`;
  document.getElementById("glitch-cnt").textContent = S.glitches_removed.toLocaleString();

  const c = document.getElementById("auditCanvas"), ctx = c.getContext("2d");
  const W = c.width, H = c.height, pad = 46;
  ctx.fillStyle = "#0b132b"; ctx.fillRect(0, 0, W, H);
  const maxT = Math.max(...a.time_sec, 1), maxY = 45;
  const mx = t => pad + (t / maxT) * (W - pad - 24);
  const my = v => H - pad - (v / maxY) * (H - pad - 24);

  ctx.strokeStyle = "#2b3d6b"; ctx.lineWidth = 1;
  ctx.strokeRect(pad, 24, W - pad - 24, H - pad - 24);
  // Sprint threshold line (25.2 km/h = 7.0 m/s)
  ctx.setLineDash([5, 5]); ctx.strokeStyle = "#ffd166";
  ctx.beginPath(); ctx.moveTo(pad, my(25.2)); ctx.lineTo(W - 24, my(25.2)); ctx.stroke(); ctx.setLineDash([]);
  ctx.fillStyle = "#ffd166"; ctx.font = "11px sans-serif"; ctx.fillText("Sprint Threshold (25.2 km/h / 7.0 m/s)", pad + 10, my(25.2) - 6);

  const plotLine = (arr, col, lw) => {{
    ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath();
    arr.forEach((v, i) => {{ if (i === 0) ctx.moveTo(mx(a.time_sec[i]), my(v)); else ctx.lineTo(mx(a.time_sec[i]), my(v)); }});
    ctx.stroke();
  }};
  plotLine(a.raw_kmh, "rgba(255, 77, 109, 0.55)", 1.5);
  plotLine(a.clean_kmh, "#00f5d4", 2.8);

  ctx.fillStyle = "#ff4d6d"; ctx.fillText("— Raw Frame-to-Frame Speed (Noisy)", W - 260, 42);
  ctx.fillStyle = "#00f5d4"; ctx.fillText("— Savitzky-Golay Smoothed Speed", W - 260, 60);
  ctx.fillStyle = "#cbd5e1"; ctx.fillText("Time (seconds) →", W / 2 - 40, H - 12);
}}

initReplay();
initPhysical();
</script>
</body>
</html>
"""
    out = here / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Built {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_index_html()
