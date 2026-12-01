# ⚽ Football Expected Goals (xG) ML Studio

An end-to-end Machine Learning & Sports Analytics application that trains a **Football Expected Goals (xG)** model from scratch on **FIFA World Cup 2022 StatsBomb Open Data** (1,430 non-penalty shots across 64 matches), incorporates **spatial freeze-frame defender & goalkeeper geometry**, validates without match-level leakage, benchmarks directly against **StatsBomb's commercial xG**, and serves an interactive **3-tab Streamlit dashboard**.

Built by **Syed Hammad Ovais** — B.Sc. Computer Science (Data Science), SRH Berlin.

---

## Key Highlights
- **Real Spatial Freeze-Frame Features:** Extracts opponent outfield defender positions inside the shot-to-goal triangle (`defenders_in_triangle` via barycentric geometry) and goalkeeper distance off the goal line (`gk_distance_to_goal`) directly from StatsBomb `shot_freeze_frame` data.
- **Leak-Free Match-Level Validation:** Uses `GroupShuffleSplit` grouped by `match_id` so shots from the same match never appear in both training and test splits.
- **Model Comparison & Calibration:** Compares regularized **Logistic Regression** vs. **Gradient Boosting (`HistGradientBoostingClassifier`)** on **ROC-AUC**, **Brier Score**, and **Probability Calibration Curves**—benchmarked directly against StatsBomb's commercial xG on the exact same held-out matches.
- **Interactive 3-Tab Streamlit Studio (`app.py`):**
  1. **🎯 Live Shot Simulator:** Interactive pitch heatmap (`turbo` contour), shot-to-goal sightline triangle, defender & GK positioning, on-pitch context HUD, and live xG probability.
  2. **📊 Model Benchmark & Calibration:** Side-by-side ROC-AUC / Brier Score comparison, calibration curve, and standardized feature log-odds impact chart.
  3. **🏆 World Cup 2022 Shot Explorer:** Filter all 64 matches by team, player (e.g., Messi, Mbappé, Giroud, Álvarez), or minimum xG; view the aggregated player xG leaderboard and top individual chances.

---

## Features Engineered (`train_xg.py`)

| Feature | Type | Description |
| :--- | :--- | :--- |
| `distance_to_goal` | Geometric | Euclidean distance (yards) from shot `(x, y)` to goal center `(120, 40)` |
| `shot_angle_deg` | Geometric | Visible goal-mouth angle (degrees) between both goalposts `(120, 36)` and `(120, 44)` |
| `defenders_in_triangle` | Freeze-Frame | Number of opponent outfield players inside the triangle formed by shooter + both posts |
| `gk_distance_to_goal` | Freeze-Frame | Goalkeeper distance (yards) off the center of the goal line |
| `is_header` | Context | Binary indicator for headed shots |
| `under_pressure` | Context | Binary indicator for shots taken under defensive pressure |
| `is_first_time` | Context | Binary indicator for first-time shots |
| `is_open_play` | Context | Open play vs. set piece / free kick |
| `is_counter_attack` | Tactical | Shot originating from a counter-attack (`play_pattern == "From Counter"`) |

---

## Project Structure

```text
football-xg-ml/
├── train_xg.py        # Data ingestion, freeze-frame feature engineering, match-level CV & model export
├── app.py             # 3-tab interactive Streamlit xG Studio & World Cup Shot Explorer
├── xg_model.joblib    # Pre-trained model + validation metrics & WC 2022 shot dataset
├── requirements.txt   # Python dependencies
└── README.md
```

---

## Quickstart

```bash
# 1. Clone the repository
git clone https://github.com/syedhammad07/football-xg-ml.git
cd football-xg-ml

# 2. Create a virtual environment & install dependencies
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Train & evaluate models (regenerates xg_model.joblib)
python train_xg.py

# 4. Launch the interactive Streamlit dashboard
streamlit run app.py
```

---

## Screenshots
*(Tip: Save screenshots of Tab 1, Tab 2, and Tab 3 into an `assets/` folder and embed them here:)*
- `assets/shot_simulator.png` — Live xG Pitch Heatmap & Shot Simulator
- `assets/model_benchmark.png` — ROC-AUC, Brier Score & Calibration Curve
- `assets/wc_explorer.png` — World Cup 2022 Player Leaderboard & Shot Map

---

## Methodological Limitations
- **Event & 2D Freeze-Frame Scope:** Public StatsBomb event data does not include 3D shot-impact height, ball speed, or continuous pre-shot defender velocity—which explains the remaining gap to commercial tracking-enhanced xG models.
- **Sample Size:** Trained on 64 FIFA World Cup 2022 matches (1,430 non-penalty shots); expanding across multiple domestic seasons (e.g., Bundesliga/La Liga open data) further reduces variance on rare shot types.
- **Data Attribution:** Match event data sourced from [StatsBomb Open Data](https://github.com/statsbomb/open-data).
