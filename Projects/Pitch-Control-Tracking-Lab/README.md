# ⚡ 25 Hz Football Tracking: Pitch Control & Sprint Load Lab

**Moving beyond event data into real 25 Hz optical player tracking (141,156 frames across 94.1 minutes): animated Pitch Control goal replays, 90-minute physical & sprint load profiling, and optical tracking glitch auditing.**

**[Open the live version](https://syedhammad07.github.io/football-analytics/Projects/Pitch-Control-Tracking-Lab/)**: scrub through all 5 real goals with live Home vs. Away Pitch Control heatmaps and player velocity arrows, inspect the 90-minute sprint leaderboard for all 26 players, and compare raw vs. Savitzky-Golay filtered speed curves directly in your browser.

[![25 Hz Pitch Control goal replay and raw vs Savitzky-Golay speed audit](figures/tracking_highlight.png)](https://syedhammad07.github.io/football-analytics/Projects/Pitch-Control-Tracking-Lab/)

Built by **Syed Hammad Ovais** — B.Sc. Computer Science (Data Science), SRH Berlin.

---

## Match Summary (Metrica Sports Open Data — Sample Game 2)

| Metric | Result |
| :--- | :--- |
| **Sampling Rate & Frames** | **25 Hz** · **141,156 frames** (94.1 minutes) |
| **Players Tracked (≥ 5 min)** | **26 players** (Home & Away) |
| **Team Total Distance** | **Home: 110.4 km** vs. **Away: 104.0 km** |
| **Top Runner** | **Home #5** — **11.87 km** · 946 m HSR · 137 m Sprint · 26.9 km/h peak |
| **Top Sprinter** | **Home #7** — **164 m** sprinting (>7.0 m/s) · 27.6 km/h peak |
| **Optical Glitches Cleaned** | **1,171 frames** (>11.5 m/s / 41.4 km/h teleport spikes clipped) |
| **Goal Sequences Extracted** | **5 Goals** (11.5s replay clips with live Pitch Control & velocity vectors) |

---

## What It Does (3 Interactive Browser Tabs)
1. **🎬 2017 UCL Final Goal Replay & Pitch Control (All 5 Goals — Juventus 1–4 Real Madrid):** Zoomed attacking-half 30 Hz replays built from exact chronological StatsBomb pass chains + shot freeze-frames for **Ronaldo (19')**, **Mandžukić (26')**, **Casemiro (60')**, **Ronaldo (63')**, and **Asensio (89')**—complete with live Pitch Control heatmaps, scorer off-the-ball movement trails, a live nearest-defender separation ruler, 4 quantitative KPIs, and a 3-card analytical breakdown per goal.
2. **⚡ 90-Min Physical & Sprint Load Lab:** Compare all 26 players from Metrica Sports Sample Game 2 (141,156 frames at 25 Hz) across **Total Distance (km)**, **High-Speed Running (5.5–7.0 m/s)**, **Sprinting (>7.0 m/s)**, **Peak Speed (km/h)**, and **High-Intensity Accelerations / Decelerations (> ±3.0 m/s²)**.
3. **🧹 Tracking Data Quality Audit:** Visualizes a real 20-second sprint burst comparing noisy raw frame-to-frame speed against **7-frame Savitzky-Golay filtered speed** after clipping 1,171 optical teleport glitches (>11.5 m/s).

---

## Run Locally

```bash
cd Projects/Pitch-Control-Tracking-Lab
pip install -r requirements.txt

# 1. Download Metrica Sample Game 2 & process all 141,156 frames (creates tracking_bundle.json)
python analyze_tracking.py

# 2. Rebuild the self-contained GitHub Pages app (index.html)
python build_web.py
```

---

## Limitations & Attribution
- Simplified real-time browser Pitch Control estimates space dominance from live player distances rather than full Spearman integral arrival-time distributions, keeping 25fps animation smooth on any device.
- Tracking and event data provided by [Metrica Sports Open Sample Data](https://github.com/metrica-sports/sample-data).
