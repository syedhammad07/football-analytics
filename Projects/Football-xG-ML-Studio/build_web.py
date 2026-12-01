"""Export trained xg_model.joblib into a self-contained interactive index.html for GitHub Pages."""

from __future__ import annotations

import json
from pathlib import Path
import joblib
import numpy as np


def build_index_html() -> None:
    here = Path(__file__).resolve().parent
    bundle = joblib.load(here / "xg_model.joblib")

    pipe = bundle["model"]
    scaler = pipe.named_steps["scaler"].named_transformers_["num"]
    clf = pipe.named_steps["clf"]

    all_shots = bundle.get("all_shots", bundle["test_shots"]).copy()
    shots_records = []
    for row in all_shots.itertuples(index=False):
        shots_records.append(
            [
                str(row.player),
                str(row.team),
                int(row.minute) if str(row.minute).isdigit() else 0,
                round(float(row.x), 1),
                round(float(row.y), 1),
                int(row.is_goal),
                round(float(row.model_xg), 3),
                round(float(row.shot_statsbomb_xg), 3),
                round(float(row.distance_to_goal), 1),
                int(row.defenders_in_triangle),
                1 if getattr(row, "split", "Test") == "Test (Unseen)" else 0,
            ]
        )

    payload = {
        "modelName": bundle["model_name"],
        "features": bundle["features"],
        "mean": [round(float(v), 6) for v in scaler.mean_],
        "scale": [round(float(v), 6) for v in scaler.scale_],
        "coef": [round(float(v), 6) for v in clf.coef_[0]],
        "intercept": round(float(clf.intercept_[0]), 6),
        "metrics": bundle["metrics_df"].to_dict(orient="records"),
        "featureImpact": bundle["feature_impact_df"].to_dict(orient="records"),
        "calibration": {
            "modelPred": [round(float(v), 4) for v in bundle["calibration"]["model_pred"]],
            "modelTrue": [round(float(v), 4) for v in bundle["calibration"]["model_true"]],
            "sbPred": [round(float(v), 4) for v in bundle["calibration"]["sb_pred"]],
            "sbTrue": [round(float(v), 4) for v in bundle["calibration"]["sb_true"]],
        },
        "summary": bundle["dataset_summary"],
        "shots": shots_records,
    }

    data_json = json.dumps(payload, separators=(",", ":"))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>⚽ Football Expected Goals (xG) ML Studio</title>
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
    --purple: #9b5de5;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.45;
  }}
  .wrap {{ max-width: 1240px; margin: 0 auto; padding: 18px; }}
  .banner {{
    background: linear-gradient(135deg, #0f2027 0%, #203a43 55%, #2c5364 100%);
    border-left: 6px solid var(--cyan);
    border-radius: 14px;
    padding: 16px 22px;
    margin-bottom: 16px;
  }}
  .banner h1 {{ margin: 0; font-size: 1.65rem; }}
  .banner p {{ margin: 4px 0 0; color: #c8f7f0; font-size: 0.94rem; }}
  .tabs {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }}
  .tab-btn {{
    background: var(--panel);
    color: var(--muted);
    border: 1px solid #263663;
    border-radius: 10px;
    padding: 9px 16px;
    font-weight: 600;
    cursor: pointer;
    font-size: 0.94rem;
  }}
  .tab-btn.active {{
    background: linear-gradient(135deg, #00bbf9, #00f5d4);
    color: #07101f;
    border-color: transparent;
  }}
  .tab-pane {{ display: none; }}
  .tab-pane.active {{ display: block; }}
  .grid-sim {{ display: grid; grid-template-columns: 360px 1fr; gap: 18px; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  @media (max-width: 920px) {{
    .grid-sim, .grid-2 {{ grid-template-columns: 1fr; }}
  }}
  .card {{
    background: var(--panel);
    border: 1px solid #23335d;
    border-radius: 14px;
    padding: 16px;
  }}
  .card h3 {{ margin: 0 0 10px; font-size: 1.05rem; color: #ffffff; }}
  .ctrl {{ margin-bottom: 10px; }}
  .ctrl label {{ display: flex; justify-content: space-between; font-size: 0.88rem; color: var(--muted); margin-bottom: 3px; }}
  .ctrl input[type=range] {{ width: 100%; accent-color: var(--cyan); }}
  .checks {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px; font-size: 0.88rem; }}
  .checks label {{ display: flex; align-items: center; gap: 6px; cursor: pointer; }}
  .kpis {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 12px 0; }}
  .kpi {{ background: var(--panel2); border-radius: 10px; padding: 10px; text-align: center; }}
  .kpi .v {{ font-size: 1.35rem; font-weight: 800; color: var(--cyan); }}
  .kpi .k {{ font-size: 0.76rem; color: var(--muted); }}
  .badge {{
    display: inline-block; padding: 5px 12px; border-radius: 999px;
    font-weight: 800; font-size: 0.88rem; color: #09101c;
  }}
  canvas {{ width: 100%; height: auto; border-radius: 12px; display: block; background: #0b132b; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; }}
  th, td {{ padding: 7px 8px; border-bottom: 1px solid #22315a; text-align: left; }}
  th {{ color: var(--cyan); position: sticky; top: 0; background: var(--panel2); }}
  .tbl-wrap {{ max-height: 270px; overflow-y: auto; border: 1px solid #22315a; border-radius: 10px; margin-bottom: 12px; }}
  .info-box {{
    background: #102542;
    border-left: 4px solid var(--blue);
    border-radius: 10px;
    padding: 12px 14px;
    margin-top: 12px;
    font-size: 0.88rem;
    color: #dbeafe;
  }}
  .filters {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 12px; }}
  @media (max-width: 800px) {{ .filters {{ grid-template-columns: 1fr 1fr; }} }}
  select, input[type=text] {{
    width: 100%; padding: 7px 10px; border-radius: 8px;
    border: 1px solid #2d4073; background: var(--panel2); color: var(--text);
  }}
  .footer {{ margin-top: 18px; font-size: 0.82rem; color: var(--muted); text-align: center; }}
  a {{ color: var(--cyan); text-decoration: none; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="banner">
    <h1>⚽ Football Expected Goals (xG) ML Studio</h1>
    <p id="banner-sub"></p>
  </div>

  <div class="tabs">
    <button class="tab-btn active" onclick="openTab('sim', this)">🎯 Interactive Shot Simulator</button>
    <button class="tab-btn" onclick="openTab('eval', this)">📊 Model Benchmark &amp; Calibration</button>
    <button class="tab-btn" onclick="openTab('explore', this)">🏆 World Cup 2022 Shot Explorer</button>
  </div>

  <!-- TAB 1 -->
  <div id="tab-sim" class="tab-pane active">
    <div class="grid-sim">
      <div class="card">
        <h3>1. Shot Location &amp; Traffic</h3>
        <div class="ctrl"><label><span>Pitch X (120 = Goal Line)</span><b id="lbl-x">109.0</b></label><input id="in-x" type="range" min="80" max="119" step="0.5" value="109" /></div>
        <div class="ctrl"><label><span>Pitch Y (40 = Center)</span><b id="lbl-y">40.0</b></label><input id="in-y" type="range" min="8" max="72" step="0.5" value="40" /></div>
        <div class="ctrl"><label><span>Defenders in Shot Triangle</span><b id="lbl-def">1</b></label><input id="in-def" type="range" min="0" max="5" step="1" value="1" /></div>
        <div class="ctrl"><label><span>GK Distance Off Line (yd)</span><b id="lbl-gk">3.0</b></label><input id="in-gk" type="range" min="0.5" max="14" step="0.5" value="3" /></div>

        <h3 style="margin-top:12px;">2. Shot Context</h3>
        <div class="checks">
          <label><input id="in-head" type="checkbox" /> Header</label>
          <label><input id="in-press" type="checkbox" /> Under Pressure</label>
          <label><input id="in-first" type="checkbox" /> First-Time Shot</label>
          <label><input id="in-open" type="checkbox" checked /> Open Play</label>
          <label><input id="in-counter" type="checkbox" /> Counter-Attack</label>
          <label><input id="in-heat" type="checkbox" checked /> xG Heatmap</label>
        </div>

        <div class="kpis">
          <div class="kpi"><div class="v" id="kpi-xg">0.000</div><div class="k">Predicted xG</div></div>
          <div class="kpi"><div class="v" id="kpi-pct">0.0%</div><div class="k">Goal Odds</div></div>
          <div class="kpi"><div class="v" id="kpi-geo">0 yd</div><div class="k">Dist / Angle</div></div>
        </div>
        <div id="chance-badge" class="badge"></div>
        <p id="shot-summary" style="font-size:0.84rem;color:var(--muted);margin-top:8px;"></p>
      </div>
      <div class="card">
        <canvas id="pitchCanvas" width="760" height="600"></canvas>
      </div>
    </div>
  </div>

  <!-- TAB 2 -->
  <div id="tab-eval" class="tab-pane">
    <div class="card" style="margin-bottom:14px;">
      <h3>Held-Out Match Validation (GroupShuffleSplit on match_id — Zero Match Leakage)</h3>
      <table>
        <thead><tr><th>Model</th><th>ROC-AUC (↑ Better)</th><th>Brier Score (↓ Better)</th></tr></thead>
        <tbody id="metrics-body"></tbody>
      </table>
    </div>
    <div class="grid-2">
      <div class="card">
        <h3>1. Model Comparison &amp; Calibration</h3>
        <canvas id="calCanvas" width="540" height="290"></canvas>
      </div>
      <div class="card">
        <h3>2. Feature Impact (Standardized Log-Odds)</h3>
        <canvas id="featCanvas" width="540" height="290"></canvas>
      </div>
    </div>
    <div class="info-box">
      <b>How to Read These Validation Charts:</b><br />
      • <b>ROC-AUC (higher = better):</b> Ranks goals above misses (0.50 = coin flip, 1.00 = perfect). Our 9-feature Logistic Regression reaches <b>0.837</b> vs. StatsBomb's commercial <b>0.851</b>.<br />
      • <b>Brier Score (lower = better):</b> Measures mean squared probability error—rewarding honest, well-calibrated probabilities (ours: <b>0.0694</b> vs. StatsBomb: <b>0.0672</b>).<br />
      • <b>Calibration Curve:</b> Points near the dashed diagonal mean predicted xG closely matches actual goal frequency.<br />
      • <b>Feature Impact:</b> Green bars boost scoring odds (wide goal angle, counter-attacks); red bars lower odds (long distance, defenders blocking the shot triangle, headers).
    </div>
  </div>

  <!-- TAB 3 -->
  <div id="tab-explore" class="tab-pane">
    <div class="card">
      <div class="filters">
        <div><label style="font-size:0.8rem;color:var(--muted);">Scope</label><select id="f-scope"><option value="all">All WC 2022 (64 Matches)</option><option value="test">Held-Out Test Matches Only</option></select></div>
        <div><label style="font-size:0.8rem;color:var(--muted);">Team</label><select id="f-team"></select></div>
        <div><label style="font-size:0.8rem;color:var(--muted);">Search Player</label><input id="f-player" type="text" placeholder="Messi, Mbappé, Giroud..." /></div>
        <div><label style="font-size:0.8rem;color:var(--muted);">Min Model xG: <b id="lbl-minxg">0.00</b></label><input id="f-minxg" type="range" min="0" max="0.5" step="0.02" value="0" /></div>
      </div>
      <div class="grid-2">
        <div>
          <canvas id="wcCanvas" width="600" height="500"></canvas>
        </div>
        <div>
          <h3 style="margin-top:0;">Top World Cup 2022 Players (Non-Penalty xG Leaderboard)</h3>
          <div class="tbl-wrap">
            <table><thead><tr><th>Player</th><th>Team</th><th>Shots</th><th>Goals</th><th>Model xG</th><th>SB xG</th><th>G - xG</th></tr></thead><tbody id="lb-body"></tbody></table>
          </div>
          <h3>Individual Shot Log (Top 100 by Model xG)</h3>
          <div class="tbl-wrap">
            <table><thead><tr><th>Player</th><th>Team</th><th>Min</th><th>Goal</th><th>Model xG</th><th>SB xG</th><th>Dist</th><th>Def</th></tr></thead><tbody id="shots-body"></tbody></table>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="footer">
    Built by <b>Syed Hammad Ovais</b> · <a href="https://github.com/syedhammad07/football-analytics/tree/main/Projects/Football-xG-ML-Studio" target="_blank">View Source on GitHub</a> · Data: StatsBomb Open Data (FIFA World Cup 2022)
  </div>
</div>

<script>
const DATA = {data_json};

document.getElementById("banner-sub").innerHTML =
  `Trained from scratch on <b>${{DATA.summary.n_shots.toLocaleString()}} World Cup 2022 non-penalty shots</b> (${{DATA.summary.n_matches}} matches) • Spatial Freeze-Frame Features • Active Model: <b>${{DATA.modelName}}</b>`;

function openTab(name, btn) {{
  document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.getElementById("tab-" + name).classList.add("active");
  btn.classList.add("active");
  if (name === "eval") drawEvalCharts();
  if (name === "explore") updateExplorer();
}}

function shotGeo(x, y) {{
  const dx = Math.max(120 - x, 0.1), dy = 40 - y;
  const dist = Math.hypot(dx, dy);
  const v1x = 120 - x, v1y = 36 - y, v2x = 120 - x, v2y = 44 - y;
  const dot = v1x * v2x + v1y * v2y;
  const norms = Math.hypot(v1x, v1y) * Math.hypot(v2x, v2y);
  const ang = Math.acos(Math.max(-1, Math.min(1, dot / Math.max(norms, 1e-8)))) * 180 / Math.PI;
  return [dist, ang];
}}

function predictXG(vec) {{
  let z = DATA.intercept;
  for (let i = 0; i < vec.length; i++) {{
    z += DATA.coef[i] * ((vec[i] - DATA.mean[i]) / DATA.scale[i]);
  }}
  return 1 / (1 + Math.exp(-z));
}}

function tier(xg) {{
  if (xg >= 0.35) return ["🔥 Big Chance (High Quality)", "#ff4d6d"];
  if (xg >= 0.15) return ["⚡ Good Scoring Opportunity", "#ffb703"];
  if (xg >= 0.06) return ["🎯 Moderate / Half-Chance", "#00bbf9"];
  return ["❄️ Low-Probability / Speculative", "#9b5de5"];
}}

function turboColor(t) {{
  t = Math.max(0, Math.min(1, t));
  const r = Math.round(255 * Math.min(1, Math.max(0, 1.5 - Math.abs(4 * t - 3))));
  const g = Math.round(255 * Math.min(1, Math.max(0, 1.5 - Math.abs(4 * t - 2))));
  const b = Math.round(255 * Math.min(1, Math.max(0, 1.5 - Math.abs(4 * t - 1))));
  return `rgba(${{r}},${{g}},${{b}},0.34)`;
}}

// Map StatsBomb half-pitch (x in [76..122], y in [0..80]) -> Vertical canvas
function drawPitchBase(ctx, W, H) {{
  ctx.fillStyle = "#0b132b";
  ctx.fillRect(0, 0, W, H);
  const mapY = y => 40 + (y / 80) * (W - 80);
  const mapX = x => H - 30 - ((x - 76) / 46) * (H - 70);

  ctx.strokeStyle = "#9ab0cc";
  ctx.lineWidth = 1.6;
  // Outer half-pitch
  ctx.strokeRect(mapY(0), mapX(120), mapY(80) - mapY(0), mapX(76) - mapX(120));
  // Penalty box (x: 102..120, y: 18..62)
  ctx.strokeRect(mapY(18), mapX(120), mapY(62) - mapY(18), mapX(102) - mapX(120));
  // 6-yard box (x: 114..120, y: 30..50)
  ctx.strokeRect(mapY(30), mapX(120), mapY(50) - mapY(30), mapX(114) - mapX(120));
  // Goal mouth (y: 36..44)
  ctx.strokeStyle = "#ffffff";
  ctx.lineWidth = 3.2;
  ctx.beginPath();
  ctx.moveTo(mapY(36), mapX(120));
  ctx.lineTo(mapY(36), mapX(121.6));
  ctx.lineTo(mapY(44), mapX(121.6));
  ctx.lineTo(mapY(44), mapX(120));
  ctx.stroke();
  // Penalty spot
  ctx.fillStyle = "#ffffff";
  ctx.beginPath(); ctx.arc(mapY(40), mapX(108), 3, 0, Math.PI * 2); ctx.fill();
  return {{ mapX, mapY }};
}}

function updateSim() {{
  const x = +document.getElementById("in-x").value;
  const y = +document.getElementById("in-y").value;
  const def = +document.getElementById("in-def").value;
  const gk = +document.getElementById("in-gk").value;
  const isHead = document.getElementById("in-head").checked ? 1 : 0;
  const isPress = document.getElementById("in-press").checked ? 1 : 0;
  const isFirst = document.getElementById("in-first").checked ? 1 : 0;
  const isOpen = document.getElementById("in-open").checked ? 1 : 0;
  const isCounter = document.getElementById("in-counter").checked ? 1 : 0;
  const showHeat = document.getElementById("in-heat").checked;

  document.getElementById("lbl-x").textContent = x.toFixed(1);
  document.getElementById("lbl-y").textContent = y.toFixed(1);
  document.getElementById("lbl-def").textContent = def;
  document.getElementById("lbl-gk").textContent = gk.toFixed(1);

  const [dist, ang] = shotGeo(x, y);
  const xg = predictXG([dist, ang, def, gk, isHead, isPress, isFirst, isOpen, isCounter]);
  const [label, col] = tier(xg);

  document.getElementById("kpi-xg").textContent = xg.toFixed(3);
  document.getElementById("kpi-pct").textContent = (xg * 100).toFixed(1) + "%";
  document.getElementById("kpi-geo").textContent = `${{dist.toFixed(1)}} yd | ${{ang.toFixed(1)}}°`;
  const b = document.getElementById("chance-badge");
  b.textContent = label; b.style.background = col;
  document.getElementById("shot-summary").textContent =
    `Shooter is ${{dist.toFixed(1)}} yds out (${{ang.toFixed(1)}}° visible goal), ${{def}} defender(s) in lane, GK ${{gk.toFixed(1)}} yds off line.`;

  const canvas = document.getElementById("pitchCanvas");
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  const {{ mapX, mapY }} = drawPitchBase(ctx, W, H);

  if (showHeat) {{
    const nx = 28, ny = 36;
    const dx = 40 / nx, dy = 80 / ny;
    for (let ix = 0; ix < nx; ix++) {{
      const gx = 80 + (ix + 0.5) * dx;
      for (let iy = 0; iy < ny; iy++) {{
        const gy = (iy + 0.5) * dy;
        const [d, a] = shotGeo(gx, gy);
        const p = predictXG([d, a, def, gk, isHead, isPress, isFirst, isOpen, isCounter]);
        ctx.fillStyle = turboColor(Math.min(1, p / 0.55));
        const px1 = mapY(gy - dy / 2), px2 = mapY(gy + dy / 2);
        const py1 = mapX(gx + dx / 2), py2 = mapX(gx - dx / 2);
        ctx.fillRect(px1, py1, px2 - px1 + 1, py2 - py1 + 1);
      }}
    }}
    drawPitchBase(ctx, W, H);
    // Re-overlay transparent heat cells lightly so lines stay crisp
    ctx.globalAlpha = 0.72;
    for (let ix = 0; ix < nx; ix++) {{
      const gx = 80 + (ix + 0.5) * dx;
      for (let iy = 0; iy < ny; iy++) {{
        const gy = (iy + 0.5) * dy;
        const [d, a] = shotGeo(gx, gy);
        const p = predictXG([d, a, def, gk, isHead, isPress, isFirst, isOpen, isCounter]);
        ctx.fillStyle = turboColor(Math.min(1, p / 0.55));
        const px1 = mapY(gy - dy / 2), px2 = mapY(gy + dy / 2);
        const py1 = mapX(gx + dx / 2), py2 = mapX(gx - dx / 2);
        ctx.fillRect(px1, py1, px2 - px1 + 1, py2 - py1 + 1);
      }}
    }}
    ctx.globalAlpha = 1.0;
  }}

  // Shot triangle
  ctx.fillStyle = "rgba(0,245,212,0.18)";
  ctx.beginPath();
  ctx.moveTo(mapY(y), mapX(x));
  ctx.lineTo(mapY(36), mapX(120));
  ctx.lineTo(mapY(44), mapX(120));
  ctx.closePath();
  ctx.fill();

  ctx.strokeStyle = "#00f5d4"; ctx.lineWidth = 1.8; ctx.setLineDash([6, 4]);
  ctx.beginPath();
  ctx.moveTo(mapY(y), mapX(x)); ctx.lineTo(mapY(36), mapX(120));
  ctx.moveTo(mapY(y), mapX(x)); ctx.lineTo(mapY(44), mapX(120));
  ctx.stroke(); ctx.setLineDash([]);

  // Goalkeeper (gold diamond)
  const gkStep = Math.min(gk, Math.max(dist - 1.5, 0.5));
  const gkX = 120 - gkStep * ((120 - x) / Math.max(dist, 0.1));
  const gkY = 40 + gkStep * ((y - 40) / Math.max(dist, 0.1));
  ctx.save(); ctx.translate(mapY(gkY), mapX(gkX)); ctx.rotate(Math.PI / 4);
  ctx.fillStyle = "#ffd166"; ctx.strokeStyle = "#111"; ctx.lineWidth = 1.8;
  ctx.fillRect(-7, -7, 14, 14); ctx.strokeRect(-7, -7, 14, 14);
  ctx.restore();

  // Defenders (amber squares)
  for (let i = 0; i < def; i++) {{
    const frac = 0.28 + 0.48 * ((i + 0.5) / def);
    const dxp = x + frac * (120 - x);
    const lat = ((i % 2) * 2 - 1) * (0.9 + 0.35 * Math.floor(i / 2));
    const dyp = Math.max(34, Math.min(46, y + frac * (40 - y) + lat));
    ctx.fillStyle = "#ff9f1c"; ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.5;
    ctx.fillRect(mapY(dyp) - 6, mapX(dxp) - 6, 12, 12);
    ctx.strokeRect(mapY(dyp) - 6, mapX(dxp) - 6, 12, 12);
  }}

  // Hollow glowing target ring + crisp white ball dot (never covers ball!)
  ctx.strokeStyle = col; ctx.lineWidth = 3.2;
  ctx.beginPath(); ctx.arc(mapY(y), mapX(x), 14, 0, Math.PI * 2); ctx.stroke();
  ctx.fillStyle = "#ffffff"; ctx.strokeStyle = "#111"; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.arc(mapY(y), mapX(x), 4.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  // Offset floating xG label
  const lx = mapY(y) + (y < 58 ? 22 : -148);
  const ly = Math.min(H - 58, mapX(x) + 12);
  ctx.fillStyle = "rgba(16,25,53,0.92)"; ctx.strokeStyle = col; ctx.lineWidth = 1.5;
  ctx.fillRect(lx, ly - 18, 128, 38); ctx.strokeRect(lx, ly - 18, 128, 38);
  ctx.fillStyle = "#fff"; ctx.font = "bold 12px sans-serif";
  ctx.fillText(`xG: ${{xg.toFixed(3)}}`, lx + 8, ly - 2);
  ctx.fillStyle = "#c8f7f0"; ctx.font = "11px sans-serif";
  ctx.fillText(`${{dist.toFixed(1)}} yd | ${{ang.toFixed(1)}}°`, lx + 8, ly + 13);

  // On-pitch Context HUD (bottom-right)
  const hud = [
    `Body: ${{isHead ? "Header" : "Foot"}}`,
    `Pressure: ${{isPress ? "YES" : "NO"}}`,
    `First-Time: ${{isFirst ? "YES" : "NO"}}`,
    `Play: ${{isOpen ? "Open Play" : "Set Piece"}}`,
    `Counter: ${{isCounter ? "YES" : "NO"}}`,
  ];
  ctx.fillStyle = "rgba(11,19,43,0.9)"; ctx.strokeStyle = "#00f5d4"; ctx.lineWidth = 1.2;
  ctx.fillRect(W - 156, H - 108, 144, 96); ctx.strokeRect(W - 156, H - 108, 144, 96);
  ctx.fillStyle = "#e0fbfc"; ctx.font = "11.5px sans-serif";
  hud.forEach((line, idx) => ctx.fillText(line, W - 146, H - 90 + idx * 17));
}}

function drawEvalCharts() {{
  // Table
  const tb = document.getElementById("metrics-body");
  tb.innerHTML = DATA.metrics.map(m =>
    `<tr><td><b>${{m.Model}}</b></td><td>${{m["ROC-AUC"].toFixed(4)}}</td><td>${{m["Brier Score"].toFixed(4)}}</td></tr>`
  ).join("");

  // Calibration curve
  const c = document.getElementById("calCanvas"), ctx = c.getContext("2d");
  const W = c.width, H = c.height, pad = 42;
  ctx.fillStyle = "#0b132b"; ctx.fillRect(0, 0, W, H);
  const mx = v => pad + (v / 0.55) * (W - pad - 20);
  const my = v => H - pad - (v / 0.55) * (H - pad - 20);

  ctx.strokeStyle = "#334778"; ctx.lineWidth = 1;
  ctx.strokeRect(pad, 20, W - pad - 20, H - pad - 20);
  ctx.setLineDash([5, 5]); ctx.strokeStyle = "#9eb3d6";
  ctx.beginPath(); ctx.moveTo(mx(0), my(0)); ctx.lineTo(mx(0.55), my(0.55)); ctx.stroke(); ctx.setLineDash([]);

  const drawLine = (xs, ys, col) => {{
    ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 2.4;
    ctx.beginPath();
    xs.forEach((x, i) => {{ if (i === 0) ctx.moveTo(mx(x), my(ys[i])); else ctx.lineTo(mx(x), my(ys[i])); }});
    ctx.stroke();
    xs.forEach((x, i) => {{ ctx.beginPath(); ctx.arc(mx(x), my(ys[i]), 4, 0, Math.PI * 2); ctx.fill(); }});
  }};
  drawLine(DATA.calibration.modelPred, DATA.calibration.modelTrue, "#ff4d6d");
  drawLine(DATA.calibration.sbPred, DATA.calibration.sbTrue, "#00bbf9");
  ctx.fillStyle = "#eef4ff"; ctx.font = "11px sans-serif";
  ctx.fillText("Predicted xG →", W / 2 - 35, H - 10);
  ctx.fillStyle = "#ff4d6d"; ctx.fillText("● Our Model", pad + 10, 36);
  ctx.fillStyle = "#00bbf9"; ctx.fillText("● StatsBomb xG", pad + 105, 36);

  // Feature impact horizontal bars
  const fc = document.getElementById("featCanvas"), fctx = fc.getContext("2d");
  const FW = fc.width, FH = fc.height;
  fctx.fillStyle = "#0b132b"; fctx.fillRect(0, 0, FW, FH);
  const items = DATA.featureImpact;
  const maxAbs = Math.max(...items.map(i => Math.abs(i["Log-Odds Impact (Std)"])), 0.5);
  const zeroX = 165 + (FW - 185) / 2;
  fctx.strokeStyle = "#64748b"; fctx.beginPath(); fctx.moveTo(zeroX, 15); fctx.lineTo(zeroX, FH - 15); fctx.stroke();
  const rowH = (FH - 30) / items.length;
  items.forEach((it, idx) => {{
    const val = it["Log-Odds Impact (Std)"];
    const y = 18 + idx * rowH;
    const bw = (val / maxAbs) * ((FW - 205) / 2);
    fctx.fillStyle = val >= 0 ? "#00c49a" : "#ff4d6d";
    fctx.fillRect(bw >= 0 ? zeroX : zeroX + bw, y, Math.abs(bw), rowH - 6);
    fctx.fillStyle = "#e2e8f0"; fctx.font = "11px sans-serif";
    fctx.fillText(it.Feature, 10, y + rowH * 0.55);
  }});
}}

function initExplorer() {{
  const teams = [...new Set(DATA.shots.map(s => s[1]))].sort();
  const sel = document.getElementById("f-team");
  sel.innerHTML = `<option value="ALL">All Teams (${{teams.length}})</option>` + teams.map(t => `<option value="${{t}}">${{t}}</option>`).join("");
  ["f-scope", "f-team", "f-player", "f-minxg"].forEach(id =>
    document.getElementById(id).addEventListener("input", updateExplorer)
  );
}}

function updateExplorer() {{
  const scope = document.getElementById("f-scope").value;
  const team = document.getElementById("f-team").value;
  const q = document.getElementById("f-player").value.trim().toLowerCase();
  const minxg = +document.getElementById("f-minxg").value;
  document.getElementById("lbl-minxg").textContent = minxg.toFixed(2);

  const rows = DATA.shots.filter(s =>
    (scope === "all" || s[10] === 1) &&
    (team === "ALL" || s[1] === team) &&
    (!q || s[0].toLowerCase().includes(q)) &&
    s[6] >= minxg
  );

  // Draw WC shot map
  const c = document.getElementById("wcCanvas"), ctx = c.getContext("2d");
  const W = c.width, H = c.height;
  const {{ mapX, mapY }} = drawPitchBase(ctx, W, H);
  let goals = 0, sumXg = 0;
  rows.forEach(s => {{
    sumXg += s[6];
    const px = mapY(s[4]), py = mapX(s[3]);
    if (s[5] === 1) {{
      goals++;
      ctx.fillStyle = "#ffd166"; ctx.strokeStyle = "#ff4d6d"; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.arc(px, py, 4.5 + s[6] * 10, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    }} else {{
      ctx.fillStyle = "rgba(0,187,249,0.42)";
      ctx.beginPath(); ctx.arc(px, py, 2.5 + s[6] * 7, 0, Math.PI * 2); ctx.fill();
    }}
  }});
  ctx.fillStyle = "#ffffff"; ctx.font = "bold 12px sans-serif";
  ctx.fillText(`${{rows.length}} Shots | ${{goals}} Goals vs ${{sumXg.toFixed(1)}} Model xG`, 14, 22);

  // Leaderboard
  const agg = {{}};
  rows.forEach(s => {{
    const key = s[0] + "|||" + s[1];
    if (!agg[key]) agg[key] = {{ p: s[0], t: s[1], sh: 0, g: 0, mxg: 0, sxg: 0 }};
    agg[key].sh++; agg[key].g += s[5]; agg[key].mxg += s[6]; agg[key].sxg += s[7];
  }});
  const lb = Object.values(agg).sort((a, b) => b.mxg - a.mxg).slice(0, 50);
  document.getElementById("lb-body").innerHTML = lb.map(r =>
    `<tr><td><b>${{r.p}}</b></td><td>${{r.t}}</td><td>${{r.sh}}</td><td>${{r.g}}</td><td>${{r.mxg.toFixed(2)}}</td><td>${{r.sxg.toFixed(2)}}</td><td>${{(r.g - r.mxg).toFixed(2)}}</td></tr>`
  ).join("");

  // Top 100 individual shots
  const topShots = [...rows].sort((a, b) => b[6] - a[6]).slice(0, 100);
  document.getElementById("shots-body").innerHTML = topShots.map(s =>
    `<tr><td>${{s[0]}}</td><td>${{s[1]}}</td><td>${{s[2]}}'</td><td>${{s[5] ? "⚽" : "—"}}</td><td><b>${{s[6].toFixed(3)}}</b></td><td>${{s[7].toFixed(3)}}</td><td>${{s[8]}} yd</td><td>${{s[9]}}</td></tr>`
  ).join("");
}}

["in-x","in-y","in-def","in-gk","in-head","in-press","in-first","in-open","in-counter","in-heat"]
  .forEach(id => document.getElementById(id).addEventListener("input", updateSim));

initExplorer();
updateSim();
</script>
</body>
</html>
"""
    out_path = here / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Built {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_index_html()
