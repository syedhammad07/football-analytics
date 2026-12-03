"""Export tracking_bundle.json into a self-contained interactive Pitch Control & Sprint Replay web app."""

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
<title>👑 25 Hz Football Tracking: Pitch Control & Sprint Load Lab</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />
<style>
  :root {{
    --bg: #090d16;
    --panel: #111827;
    --panel2: #1a2234;
    --border: #28354f;
    --text: #f8fafc;
    --muted: #94a3b8;
    --gold: #f5c542;
    --royal: #3b82f6;
    --crimson: #ef4444;
    --emerald: #10b981;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
  }}
  h1, h2, h3, .kpi .v {{ font-family: "Space Grotesk", sans-serif; letter-spacing: -0.02em; }}
  .mono {{ font-family: "JetBrains Mono", monospace; }}
  .wrap {{ max-width: 1220px; margin: 0 auto; padding: 20px; }}
  .banner {{
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #172554 100%);
    border-left: 5px solid var(--gold);
    border-radius: 16px;
    padding: 18px 24px;
    margin-bottom: 18px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.35);
  }}
  .banner h1 {{ margin: 0; font-size: 1.75rem; color: #ffffff; }}
  .banner p {{ margin: 5px 0 0; color: #cbd5e1; font-size: 0.94rem; }}
  .tabs {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }}
  .tab-btn {{
    font-family: "Space Grotesk", sans-serif;
    background: var(--panel); color: var(--muted); border: 1px solid var(--border);
    border-radius: 10px; padding: 10px 18px; font-weight: 600; cursor: pointer; font-size: 0.94rem;
    transition: all 0.15s ease;
  }}
  .tab-btn:hover {{ border-color: var(--gold); color: var(--text); }}
  .tab-btn.active {{
    background: linear-gradient(135deg, #f5c542, #eab308);
    color: #090d16; border-color: transparent;
  }}
  .tab-pane {{ display: none; }}
  .tab-pane.active {{ display: block; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 16px; padding: 18px; margin-bottom: 16px;
  }}
  .card h3 {{ margin: 0 0 10px; font-size: 1.08rem; }}
  .controls {{ display: flex; gap: 12px; flex-wrap: wrap; align-items: center; margin-bottom: 12px; }}
  select, button.ctrl-btn {{
    font-family: "Inter", sans-serif;
    background: var(--panel2); color: var(--text); border: 1px solid var(--border);
    border-radius: 8px; padding: 8px 12px; font-size: 0.88rem; cursor: pointer;
  }}
  button.play-btn {{
    font-family: "Space Grotesk", sans-serif;
    background: var(--gold); color: #090d16; font-weight: 700; border: none; min-width: 96px;
  }}
  input[type=range] {{ accent-color: var(--gold); }}
  .source-pill {{
    display: inline-block; font-size: 0.78rem; padding: 3px 10px; border-radius: 999px;
    background: rgba(59, 130, 246, 0.16); color: #93c5fd; border: 1px solid rgba(59,130,246,0.35);
    margin-bottom: 8px;
  }}
  .kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-bottom: 14px; }}
  @media (max-width: 820px) {{ .kpis {{ grid-template-columns: repeat(2, 1fr); }} }}
  .kpi {{ background: var(--panel2); border: 1px solid var(--border); border-radius: 12px; padding: 12px; text-align: center; }}
  .kpi .v {{ font-size: 1.4rem; font-weight: 700; color: var(--gold); }}
  .kpi .k {{ font-size: 0.78rem; color: var(--muted); }}
  canvas {{ width: 100%; height: auto; border-radius: 12px; display: block; background: #0c1f1a; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1.25fr; gap: 16px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 12px; }}
  .kpi-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 14px; }}
  .an-card {{ background: var(--panel2); border: 1px solid var(--border); border-top: 3px solid var(--gold); border-radius: 12px; padding: 13px 15px; }}
  .an-card h4 {{ font-family: "Space Grotesk", sans-serif; margin: 0 0 6px; font-size: 0.94rem; color: var(--gold); }}
  .an-card p {{ margin: 0; font-size: 0.85rem; color: #dbeafe; line-height: 1.5; }}
  @media (max-width: 900px) {{ .grid-2, .grid-3, .kpi-4 {{ grid-template-columns: 1fr; }} }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; }}
  th, td {{ padding: 8px; border-bottom: 1px solid var(--border); text-align: left; }}
  th {{ font-family: "Space Grotesk", sans-serif; color: var(--gold); position: sticky; top: 0; background: var(--panel2); }}
  .tbl-wrap {{ max-height: 390px; overflow-y: auto; border: 1px solid var(--border); border-radius: 10px; }}
  .info-box {{
    background: #131c31; border-left: 4px solid var(--royal); border-radius: 10px;
    padding: 12px 15px; margin-top: 12px; font-size: 0.88rem; color: #dbeafe;
  }}
  .footer {{ margin-top: 16px; font-size: 0.82rem; color: var(--muted); text-align: center; }}
  a {{ color: var(--gold); text-decoration: none; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="banner">
    <h1>👑 Football Tracking: Pitch Control &amp; Sprint Load Lab</h1>
    <p id="banner-sub"></p>
  </div>

  <div class="tabs">
    <button class="tab-btn active" onclick="openTab('replay', this)">🎬 Goal Replay &amp; Pitch Control</button>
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
        <label style="font-size:0.86rem;"><input id="chk-pc" type="checkbox" checked /> Live Pitch Control</label>
        <label style="font-size:0.86rem;"><input id="chk-trail" type="checkbox" checked /> Ball Trail</label>
        <span id="clock-lbl" class="mono" style="margin-left:auto;font-size:0.86rem;font-weight:700;color:var(--gold);"></span>
      </div>
      <div id="source-pill" class="source-pill"></div>
      <input id="frame-slider" type="range" min="0" max="100" value="0" style="width:100%;margin-bottom:10px;" />
      <canvas id="replayCanvas" width="1050" height="680"></canvas>
      <div id="clip-note" class="info-box"></div>
      <div id="clip-kpis" class="kpi-4"></div>
      <div id="clip-cards" class="grid-3"></div>
    </div>
  </div>

  <!-- TAB 2: PHYSICAL LOAD -->
  <div id="tab-physical" class="tab-pane">
    <div class="kpis" id="kpi-row"></div>
    <div class="card">
      <div class="controls">
        <h3 style="margin:0;">Top 12 Players by Physical Metric (Metrica 25 Hz Full Match):</h3>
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
        • Optical tracking cameras occasionally drop or swap player IDs for 1–2 frames, creating impossible "teleport" spikes (&gt;41.4 km/h / 11.5 m/s).<br />
        • Across this 90-minute match, our pipeline flagged and cleaned <b id="glitch-cnt"></b> unrealistic frame spikes before applying a <b>7-frame Savitzky-Golay filter</b>—preserving real sprint peaks while removing frame-to-frame noise.
      </div>
    </div>
  </div>

  <div class="footer">
    Built by <b>Syed Hammad Ovais</b> · <a href="https://github.com/syedhammad07/football-analytics/tree/main/Projects/Pitch-Control-Tracking-Lab" target="_blank">View Source on GitHub</a> · Data: StatsBomb Open Data (2017 UCL Final) &amp; Metrica Sports Open 25 Hz Tracking
  </div>
</div>

<script>
const DATA = {data_json};
const S = DATA.match_summary;
document.getElementById("banner-sub").innerHTML =
  `Cristiano Ronaldo 2017 UCL Final Tactical Analysis (Real Madrid vs Juventus) + Metrica 25 Hz Full-Match Tracking (${{S.frames.toLocaleString()}} frames • ${{S.duration_min}} mins)`;

// Default to Cristiano Ronaldo's 2017 UCL Final goal (index 0)
let defaultIdx = 0;
let activeClip = DATA.goal_clips[defaultIdx];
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
  sel.value = String(defaultIdx);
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
  timer = setTimeout(tick, Math.round(62 / spd));
}}

function drawReplayFrame() {{
  const c = document.getElementById("replayCanvas"), ctx = c.getContext("2d");
  const W = c.width, H = c.height, padL = 36, padR = 46, padY = 48;
  // ZOOMED ATTACKING HALF: x in [52.5 .. 106.5] meters -> 2x clearer player & pocket visibility!
  const X_MIN = 52.5, X_MAX = 106.5;
  const mx = x => padL + ((x - X_MIN) / (X_MAX - X_MIN)) * (W - padL - padR);
  const my = y => padY + (y / 68) * (H - 2 * padY);

  // Deep stadium turf with mowing stripes
  ctx.fillStyle = "#0c1f1a"; ctx.fillRect(0, 0, W, H);
  for (let s = 0; s < 6; s++) {{
    if (s % 2 === 0) {{
      ctx.fillStyle = "rgba(255,255,255,0.025)";
      const sx0 = X_MIN + s * 9.0;
      ctx.fillRect(mx(sx0), my(0), mx(sx0 + 9.0) - mx(sx0), my(68) - my(0));
    }}
  }}

  const f = activeClip.frames[frameIdx];
  const prev = activeClip.frames[Math.max(0, frameIdx - 1)];

  // 1. Live Pitch Control Surface across Attacking Half (soft Royal Blue vs Crimson)
  let homeCtrlCells = 0, totalCells = 0;
  if (document.getElementById("chk-pc").checked) {{
    const nx = 34, ny = 24;
    const dx = (105.0 - X_MIN) / nx, dy = 68.0 / ny;
    for (let ix = 0; ix < nx; ix++) {{
      const gx = X_MIN + (ix + 0.5) * dx;
      for (let iy = 0; iy < ny; iy++) {{
        const gy = (iy + 0.5) * dy;
        let minH = 999, minA = 999;
        for (const p of f.home) {{ const d = Math.hypot(gx - p[1], gy - p[2]); if (d < minH) minH = d; }}
        for (const p of f.away) {{ const d = Math.hypot(gx - p[1], gy - p[2]); if (d < minA) minA = d; }}
        const pHome = 1 / (1 + Math.exp((minH - minA) * 0.42));
        if (pHome > 0.5) homeCtrlCells++;
        totalCells++;
        if (pHome >= 0.5) {{
          ctx.fillStyle = `rgba(59, 130, 246, ${{((pHome - 0.5) * 0.48).toFixed(3)}})`;
        }} else {{
          ctx.fillStyle = `rgba(239, 68, 68, ${{((0.5 - pHome) * 0.44).toFixed(3)}})`;
        }}
        ctx.fillRect(mx(gx - dx / 2), my(gy - dy / 2), mx(gx + dx / 2) - mx(gx - dx / 2) + 1, my(gy + dy / 2) - my(gy - dy / 2) + 1);
      }}
    }}
  }}

  // 2. Crisp Zoomed Attacking-Half FIFA Pitch Markings
  ctx.strokeStyle = "rgba(241, 245, 249, 0.78)"; ctx.lineWidth = 2.0;
  // Halfway line + touchlines + goal line
  ctx.strokeRect(mx(52.5), my(0), mx(105) - mx(52.5), my(68) - my(0));
  // Center circle right arc
  ctx.beginPath();
  ctx.arc(mx(52.5), my(34), (9.15 / (X_MAX - X_MIN)) * (W - padL - padR), -Math.PI / 2, Math.PI / 2);
  ctx.stroke();
  // Penalty box (88.5..105, 13.84..54.16)
  ctx.strokeRect(mx(88.5), my(13.84), mx(105) - mx(88.5), my(54.16) - my(13.84));
  // 6-yard box (99.5..105, 24.84..43.16)
  ctx.strokeRect(mx(99.5), my(24.84), mx(105) - mx(99.5), my(43.16) - my(24.84));
  // Penalty spot (94m, 34m)
  ctx.fillStyle = "#ffffff";
  ctx.beginPath(); ctx.arc(mx(94.0), my(34.0), 3.5, 0, Math.PI * 2); ctx.fill();
  // Goal frame (105..106.4, 30.34..37.66)
  ctx.strokeStyle = "#f5c542"; ctx.lineWidth = 3.5;
  ctx.beginPath();
  ctx.moveTo(mx(105), my(30.34)); ctx.lineTo(mx(106.3), my(30.34));
  ctx.lineTo(mx(106.3), my(37.66)); ctx.lineTo(mx(105), my(37.66));
  ctx.stroke();

  // 2b. Pulsing Target Space Pocket (shows where CR7 anticipates the cutback BEFORE arriving!)
  if (activeClip.target_pocket) {{
    const [tx, ty] = activeClip.target_pocket;
    const pulse = 22 + 5 * Math.sin(frameIdx * 0.28);
    ctx.strokeStyle = "rgba(245, 197, 66, 0.72)"; ctx.lineWidth = 2.0; ctx.setLineDash([5, 4]);
    ctx.beginPath(); ctx.arc(mx(tx), my(ty), pulse, 0, Math.PI * 2); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "rgba(245, 197, 66, 0.12)";
    ctx.beginPath(); ctx.arc(mx(tx), my(ty), pulse, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#f5c542"; ctx.font = "bold 10px Space Grotesk, sans-serif"; ctx.textAlign = "center";
    ctx.fillText("TARGET SPACE", mx(tx), my(ty) - pulse - 6);
  }}

  // 3. Ball Pass/Shot Trail
  if (document.getElementById("chk-trail").checked) {{
    ctx.strokeStyle = "rgba(255, 255, 255, 0.85)"; ctx.lineWidth = 2.8;
    ctx.beginPath();
    let started = false;
    for (let k = 0; k <= frameIdx; k++) {{
      const b = activeClip.frames[k].ball;
      if (b) {{
        if (!started) {{ ctx.moveTo(mx(b[0]), my(b[1])); started = true; }}
        else ctx.lineTo(mx(b[0]), my(b[1]));
      }}
    }}
    ctx.stroke();
  }}

  // 3b. Scorer Off-the-Ball Movement & Anticipation Trail (glowing royal gold dashed path)
  const scorerTag = activeClip.scorer_tag || "CR7";
  const gkTag = activeClip.gk_tag || "Buffon";
  ctx.strokeStyle = "#f5c542"; ctx.lineWidth = 3.6; ctx.setLineDash([8, 5]);
  ctx.beginPath();
  let scStarted = false;
  for (let k = 0; k <= frameIdx; k++) {{
    const sc = activeClip.frames[k].home.find(p => p[0] === scorerTag);
    if (sc) {{
      if (!scStarted) {{ ctx.moveTo(mx(sc[1]), my(sc[2])); scStarted = true; }}
      else ctx.lineTo(mx(sc[1]), my(sc[2]));
    }}
  }}
  ctx.stroke(); ctx.setLineDash([]);

  // 4. Draw Players with Crisp Labels Underneath (Zero Clutter!)
  const drawTeam = (players, prevPlayers, fill, stroke, labelCol) => {{
    const pmap = Object.fromEntries(prevPlayers.map(p => [p[0], p]));
    for (const p of players) {{
      const isScorer = p[0] === scorerTag;
      const px = mx(p[1]), py = my(p[2]);
      const pp = pmap[p[0]];
      if (pp) {{
        const vx = (p[1] - pp[1]) * 6.5, vy = (p[2] - pp[2]) * 6.5;
        if (Math.hypot(vx, vy) > 0.25) {{
          ctx.strokeStyle = isScorer ? "#f5c542" : stroke; ctx.lineWidth = isScorer ? 3.0 : 1.8;
          ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(mx(p[1] + vx), my(p[2] + vy)); ctx.stroke();
        }}
      }}
      if (isScorer) {{
        ctx.strokeStyle = "#f5c542"; ctx.lineWidth = 3.0;
        ctx.beginPath(); ctx.arc(px, py, 19, 0, Math.PI * 2); ctx.stroke();
      }}
      ctx.fillStyle = fill; ctx.strokeStyle = isScorer ? "#f5c542" : stroke; ctx.lineWidth = isScorer ? 3.0 : 2.0;
      ctx.beginPath(); ctx.arc(px, py, isScorer ? 13 : 10, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

      // Readable player name pill below dot
      ctx.font = isScorer ? "bold 12px Space Grotesk, sans-serif" : "600 10.5px Inter, sans-serif";
      ctx.textAlign = "center"; ctx.textBaseline = "top";
      ctx.fillStyle = isScorer ? "#f5c542" : labelCol;
      ctx.fillText(p[0], px, py + (isScorer ? 16 : 12));
    }}
  }};
  const attIsRM = activeClip.team === "Real Madrid";
  drawTeam(f.home, prev.home, attIsRM ? "#f8fafc" : "#1f2937", attIsRM ? "#3b82f6" : "#f8fafc", "#e2e8f0");
  drawTeam(f.away, prev.away, attIsRM ? "#ef4444" : "#f8fafc", attIsRM ? "#ffffff" : "#3b82f6", attIsRM ? "#fca5a5" : "#93c5fd");

  // 4b. Live Nearest-Defender Separation Ruler (shows live separation in real meters!)
  const scNow = f.home.find(p => p[0] === scorerTag);
  if (scNow) {{
    let nearest = null, minD = 999;
    for (const d of f.away) {{
      if (d[0] === gkTag) continue;
      const dist = Math.hypot(scNow[1] - d[1], scNow[2] - d[2]);
      if (dist < minD) {{ minD = dist; nearest = d; }}
    }}
    if (nearest) {{
      ctx.strokeStyle = "#fca5a5"; ctx.lineWidth = 1.8; ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(mx(scNow[1]), my(scNow[2]));
      ctx.lineTo(mx(nearest[1]), my(nearest[2]));
      ctx.stroke(); ctx.setLineDash([]);
      const midX = (mx(scNow[1]) + mx(nearest[1])) / 2;
      const midY = (my(scNow[2]) + my(nearest[2])) / 2 - 8;
      ctx.fillStyle = "rgba(9,13,22,0.88)";
      ctx.fillRect(midX - 36, midY - 10, 72, 18);
      ctx.fillStyle = "#fca5a5"; ctx.font = "bold 10px JetBrains Mono, monospace";
      ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(`${{minD.toFixed(1)}}m gap`, midX, midY - 1);
    }}
  }}

  // 5. Ball
  if (f.ball) {{
    ctx.fillStyle = "#ffffff"; ctx.strokeStyle = "#090d16"; ctx.lineWidth = 2.0;
    ctx.beginPath(); ctx.arc(mx(f.ball[0]), my(f.ball[1]), 6.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }}

  // 6. Live Phase Callout Banner at top of pitch
  if (f.phase) {{
    ctx.fillStyle = "rgba(9, 13, 22, 0.88)";
    ctx.fillRect(padL, 8, W - padL - padR, 30);
    ctx.strokeStyle = "#f5c542"; ctx.lineWidth = 1.2;
    ctx.strokeRect(padL, 8, W - padL - padR, 30);
    ctx.fillStyle = "#f5c542"; ctx.font = "bold 13px Space Grotesk, sans-serif";
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(f.phase, W / 2, 23);
  }}

  const mins = Math.floor(f.t / 60), secs = (f.t % 60).toFixed(1).padStart(4, "0");
  const homePct = totalCells ? Math.round((homeCtrlCells / totalCells) * 100) : 50;
  document.getElementById("clock-lbl").textContent =
    `${{mins}}:${{secs}}  |  Attacking Half Control: ${{activeClip.team}} ${{homePct}}% — ${{activeClip.opponent}} ${{100 - homePct}}%`;
  document.getElementById("source-pill").textContent =
    `Data Source: ${{activeClip.source || "StatsBomb Open Data"}}  •  30 Hz Zoomed Tactical View`;
  document.getElementById("clip-note").innerHTML =
    `<b>Tactical Breakdown (Gold Halo &amp; Dashed Run = ${{scorerTag}} | Red Ruler = Live Separation From Nearest Marker):</b> ${{activeClip.note || ""}}`;

  if (activeClip.analytics) {{
    document.getElementById("clip-kpis").innerHTML = activeClip.analytics.kpis
      .map(item => `<div class="kpi"><div class="v">${{item.v}}</div><div class="k">${{item.k}}</div></div>`)
      .join("");
    document.getElementById("clip-cards").innerHTML = activeClip.analytics.cards
      .map(c => `<div class="an-card"><h4>${{c.title}}</h4><p>${{c.body}}</p></div>`)
      .join("");
  }}
}}

function initPhysical() {{
  const topPeak = Math.max(...DATA.leaderboard.map(r => r.peak_kmh));
  document.getElementById("kpi-row").innerHTML = [
    [S.frames.toLocaleString(), "25 Hz Frames"],
    [`${{S.home_total_km}} km`, "Home Total Dist"],
    [`${{S.away_total_km}} km`, "Away Total Dist"],
    [`${{topPeak.toFixed(1)}} km/h`, "Match Peak Speed"],
    [S.glitches_removed.toLocaleString(), "Tracking Glitches Fixed"],
  ].map(([v, k]) => `<div class="kpi"><div class="v">${{v}}</div><div class="k">${{k}}</div></div>`).join("");

  document.getElementById("phys-body").innerHTML = DATA.leaderboard.map(r =>
    `<tr><td><b style="color:${{r.team==='Home'?'#f5c542':'#f87171'}}">${{r.player}}</b></td><td class="mono">${{r.minutes}}</td><td class="mono"><b>${{r.distance_km}}</b></td><td class="mono">${{r.hsr_m}}</td><td class="mono">${{r.sprint_m}}</td><td class="mono">${{r.peak_kmh}}</td><td class="mono">${{r.hi_accels}}</td><td class="mono">${{r.hi_decels}}</td></tr>`
  ).join("");
}}

function drawPhysicalChart() {{
  const key = document.getElementById("metric-select").value;
  const top = [...DATA.leaderboard].sort((a, b) => b[key] - a[key]).slice(0, 12);
  const c = document.getElementById("physCanvas"), ctx = c.getContext("2d");
  const W = c.width, H = c.height;
  ctx.fillStyle = "#0f172a"; ctx.fillRect(0, 0, W, H);
  const maxV = Math.max(...top.map(r => r[key]), 1);
  const rowH = (H - 30) / top.length;
  top.forEach((r, i) => {{
    const y = 16 + i * rowH;
    const bw = (r[key] / maxV) * (W - 155);
    ctx.fillStyle = r.team === "Home" ? "#3b82f6" : "#ef4444";
    ctx.fillRect(94, y, bw, rowH - 7);
    ctx.fillStyle = "#f8fafc"; ctx.font = "11.5px Inter, sans-serif"; ctx.textAlign = "left";
    ctx.fillText(r.player, 10, y + rowH * 0.52);
    ctx.fillStyle = "#f5c542"; ctx.font = "bold 11px JetBrains Mono, monospace";
    ctx.fillText(r[key], 100 + bw, y + rowH * 0.52);
  }});
}}

function drawAuditChart() {{
  const a = DATA.audit_sample;
  document.getElementById("audit-title").textContent =
    `Raw vs. Savitzky-Golay Filtered Speed Profile — ${{a.player}} (20-Second Sprint Burst)`;
  document.getElementById("glitch-cnt").textContent = S.glitches_removed.toLocaleString();

  const c = document.getElementById("auditCanvas"), ctx = c.getContext("2d");
  const W = c.width, H = c.height, pad = 46;
  ctx.fillStyle = "#0f172a"; ctx.fillRect(0, 0, W, H);
  const maxT = Math.max(...a.time_sec, 1), maxY = 45;
  const mx = t => pad + (t / maxT) * (W - pad - 24);
  const my = v => H - pad - (v / maxY) * (H - pad - 24);

  ctx.strokeStyle = "#28354f"; ctx.lineWidth = 1;
  ctx.strokeRect(pad, 24, W - pad - 24, H - pad - 24);
  ctx.setLineDash([5, 5]); ctx.strokeStyle = "#f5c542";
  ctx.beginPath(); ctx.moveTo(pad, my(25.2)); ctx.lineTo(W - 24, my(25.2)); ctx.stroke(); ctx.setLineDash([]);
  ctx.fillStyle = "#f5c542"; ctx.font = "11px JetBrains Mono, monospace"; ctx.fillText("Sprint Threshold (25.2 km/h / 7.0 m/s)", pad + 10, my(25.2) - 6);

  const plotLine = (arr, col, lw) => {{
    ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath();
    arr.forEach((v, i) => {{ if (i === 0) ctx.moveTo(mx(a.time_sec[i]), my(v)); else ctx.lineTo(mx(a.time_sec[i]), my(v)); }});
    ctx.stroke();
  }};
  plotLine(a.raw_kmh, "rgba(239, 68, 68, 0.55)", 1.5);
  plotLine(a.clean_kmh, "#3b82f6", 2.8);

  ctx.fillStyle = "#ef4444"; ctx.fillText("— Raw Frame-to-Frame Speed (Noisy)", W - 290, 42);
  ctx.fillStyle = "#60a5fa"; ctx.fillText("— Savitzky-Golay Smoothed Speed", W - 290, 60);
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
