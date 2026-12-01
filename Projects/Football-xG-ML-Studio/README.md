# ⚽ Football Expected Goals (xG) ML Studio

**Train a Football Expected Goals (xG) ML model from scratch on FIFA World Cup 2022 data with spatial freeze-frame features, simulate live shots on an xG heatmap, and explore every World Cup player.**

**[Open the live version](https://syedhammad07.github.io/football-analytics/Projects/Football-xG-ML-Studio/)**: simulate any shot on an interactive pitch heatmap, inspect model calibration vs. StatsBomb commercial xG, and search all 1,430 World Cup 2022 non-penalty shots directly in the browser—or run the Python/Streamlit version locally below.

[![Football xG ML Studio: xG heatmap and held-out calibration curve vs StatsBomb](figures/xg_ml_highlight.png)](https://syedhammad07.github.io/football-analytics/Projects/Football-xG-ML-Studio/)

Built by **Syed Hammad Ovais** — B.Sc. Computer Science (Data Science), SRH Berlin.

---

## Validation Results (Held-Out Matches — Zero Match Leakage)

Evaluated using `GroupShuffleSplit` on `match_id` across 64 FIFA World Cup 2022 matches (1,430 non-penalty shots, 10.63% conversion rate):

| Model | ROC-AUC (↑ Better) | Brier Score (↓ Better) |
| :--- | :---: | :---: |
| **Our Logistic Regression (9 Features)** | **0.8367** | **0.0694** |
| Gradient Boosting (`HistGradientBoosting`) | 0.8350 | 0.0737 |
| StatsBomb Commercial xG *(Benchmark)* | 0.8507 | 0.0672 |

- **Adding spatial freeze-frame features** (`defenders_in_triangle`, `gk_distance_to_goal`, `is_counter_attack`) boosted ROC-AUC from **0.803 → 0.837** and cut Brier Score from **0.0737 → 0.0694**—closing within **0.014 AUC** of StatsBomb's commercial model.
- **Why Logistic Regression beat Gradient Boosting:** On ~1,070 training shots with clean geometric relationships, regularized linear probabilities generalize and calibrate better than tree boosting.

---

## What It Does (3 Interactive Tabs)
1. **🎯 Live Shot Simulator:** Adjust pitch `(x, y)`, defenders inside the shot triangle, goalkeeper distance off the line, and shot context (`Header`, `Under Pressure`, `First-Time`, `Open Play`, `Counter-Attack`) with a live `turbo` xG heatmap, sightline triangle, and on-pitch context HUD.
2. **📊 Model Benchmark & Calibration:** ROC-AUC & Brier comparison vs. StatsBomb, calibration curve, standardized feature log-odds impact chart, and plain-English metric guide.
3. **🏆 World Cup 2022 Shot Explorer:** Filter all 64 matches (or held-out test matches only) by team, player (Messi, Mbappé, Giroud, Álvarez, etc.), and minimum xG; includes a Top 50 Player xG Leaderboard and Top 100 Shot Log.

---

## Features Engineered (`train_xg.py`)

| Feature | Type | Description |
| :--- | :--- | :--- |
| `distance_to_goal` | Geometric | Euclidean distance (yards) from shot `(x, y)` to goal center `(120, 40)` |
| `shot_angle_deg` | Geometric | Visible goal-mouth angle (degrees) between both goalposts `(120, 36)` and `(120, 44)` |
| `defenders_in_triangle` | Freeze-Frame | Opponent outfield players inside the triangle formed by shooter + both posts (barycentric test) |
| `gk_distance_to_goal` | Freeze-Frame | Goalkeeper distance (yards) off the center of the goal line |
| `is_header` | Context | Binary indicator for headed shots |
| `under_pressure` | Context | Binary indicator for shots taken under defensive pressure |
| `is_first_time` | Context | Binary indicator for first-time shots |
| `is_open_play` | Context | Open play vs. set piece / free kick |
| `is_counter_attack` | Tactical | Shot originating from a counter-attack (`play_pattern == "From Counter"`) |

---

## Run Locally (Python / Streamlit)

```bash
cd Projects/Football-xG-ML-Studio
pip install -r requirements.txt

# 1. Train & benchmark models (creates xg_model.joblib)
python train_xg.py

# 2. Rebuild the static GitHub Pages web app (index.html)
python build_web.py

# 3. Or launch the local Streamlit dashboard
streamlit run app.py
```

---

## Limitations & Attribution
- Public StatsBomb event data omits 3D shot height and continuous pre-shot defender velocity, explaining the remaining 0.014 ROC-AUC gap to commercial tracking-enhanced xG.
- Match event data provided by [StatsBomb Open Data](https://github.com/statsbomb/open-data).
