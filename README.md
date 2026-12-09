# ⚽ Football Analytics

> Data analysis projects on football, built with Python and open event data.
>
> Author: **Hammad** · BSc Computer Science (Data Science) · Python · pandas · matplotlib · mplsoccer · Jupyter
>
> [LinkedIn](https://www.linkedin.com/in/syedhammadovais) · findings from each project are posted there first

I pick a question people usually answer with opinions, then try to answer it with data: event data, xG and simulation, written up as an article with charts.

Projects are grouped by competition. Each project has its own folder with an article, notebooks and charts; the data pipeline and chart helpers in `src/` are shared.

## Projects

### 🏴󠁧󠁢󠁥󠁮󠁧󠁿 [Premier League](Premier-League/)

| Project | Question | Highlights |
| --- | --- | --- |
| 🦊 [**Leicester City 2015-16 Miracle**](Premier-League/Leicester-City-2015-16-Miracle/) | How did a 5000–1 outsider win the Premier League? | 1.3M events · 28 charts · 48 findings · [article](Premier-League/Leicester-City-2015-16-Miracle/docs/ARTICLE.md) |
| 🔵 [**Chelsea 2016-17: From 10th to Champions**](Premier-League/Chelsea-2016-17-Conte/) | How did Conte turn a 10th-place team into champions? | 21 figures · 35 findings · [report](Premier-League/Chelsea-2016-17-Conte/docs/ARTICLE.md) |

### 🧠 [Managers](Managers/)

| Project | Question | Highlights |
| --- | --- | --- |
| 🔴 [**Xabi Alonso 23-24**](Managers/Xabi-Alonso-23-24/) | How did Xabi Alonso's Leverkusen go a whole Bundesliga season unbeaten? | 12 charts · [report](Managers/Xabi-Alonso-23-24/docs/ARTICLE.md) · [PDF](Managers/Xabi-Alonso-23-24/reports/Leverkusen_2023-24_Alonso_article.pdf) · [one-page report](Managers/Xabi-Alonso-23-24/reports/Leverkusen_build_up_one_page.pdf) |
| 🔵 [**Fabian Hürzeler, Brighton 26-27**](Managers/Fabian-Hurzeler-Brighton-26-27/) | What changed at Brighton this season, and was it his tactics, the sales, or the signings? | 4 data files · 2 charts · [report](Managers/Fabian-Hurzeler-Brighton-26-27/docs/ARTICLE.md) |

### 👤 [Players](Players/)

| Project | Question | Highlights |
| --- | --- | --- |
| 🩵 [**Yaya Touré: Was He Under-Rated?**](Players/Yaya-Toure-Man-City/) | Was Yaya Touré under-rated, and who really was? | 1,629 midfielder-seasons · under-rated model · 11 charts · [report](Players/Yaya-Toure-Man-City/docs/ARTICLE.md) |
| 🪄 [**David Silva: The Most Under-Rated Great?**](Players/David-Silva-Man-City/) | Why is the decade's best creator left out of the all-time conversation? | 757 midfielder-seasons · recognition model · sourced player quotes · 9 charts · [report](Players/David-Silva-Man-City/docs/ARTICLE.md) |
| 🎯 [**Christian Eriksen: The Most Productive Midfielder Nobody Talks About?**](Players/Christian-Eriksen-Spurs/) | More goals + assists than any midfielder of his time, and almost forgotten | xG and xA · shooting and risk · pizza charts · recognition model · sourced quotes · 11 charts · [report](Players/Christian-Eriksen-Spurs/docs/ARTICLE.md) |
| 📰 [**The Quiet Captain: Ilkay Gündoğan**](Players/Ilkay-Gundogan-Man-City/) | Eight seasons, eight roles: a season-by-season magazine on City's most under-rated captain | magazine layout (HTML/CSS → PDF) · role fingerprint · beeswarm · sourced quotes · 7 charts · [PDF](Players/Ilkay-Gundogan-Man-City/output/The_Quiet_Captain_Gundogan.pdf) |

### 🛠️ [Projects](Projects/)

| Tool | What it does | Highlights |
| --- | --- | --- |
| 🧾 [**Transfer Report Card**](Projects/Transfer-Report-Card/) | Was the signing worth the fee? Grades every paid transfer in the top five leagues against what that fee usually buys | 5,628 signings, 3,510 graded · 2017/18 to now · backtest r = 0.50 |
| ⚖️ [**Midfield Matchup (Premier League Edition)**](Projects/Midfield-Matchup/) | Compare two to four Premier League midfielders, by season or whole career, with weekly-updated role leaderboards | 4,530 player-seasons · 1992/93 to now · 24 stats from 2008/09 · [**open the tool**](https://syedhammad07.github.io/football-analytics/Projects/Midfield-Matchup/) |
| 🔎 [**Scout Finder**](Projects/Scout-Finder/) | Who plays like a star, for less? Search the Premier League or all of Europe's top five leagues, filter by age and price | 2,474 players in five leagues, 2025/26 · Premier League 2026/27 so far · 27 stats · Transfermarkt values · clubs as of summer 2026 · [**open the tool**](https://syedhammad07.github.io/football-analytics/Projects/Scout-Finder/) |
| 🧬 [**Player Style Finder**](Projects/Player-Style-Finder/) | Find footballers who play alike and see why each match works, with machine learning on StatsBomb event data | 1,350 players incl. 99 goalkeepers · Premier League, La Liga, Serie A, Ligue 1, 2015/16 · 284 past seasons (Barcelona 2004–21, Arsenal, PSG, Leverkusen) · find similar numbers in any Premier League season 2014/15–2026/27 · 42 style stats · 13 roles · team styles · role map · [**open the tool**](https://syedhammad07.github.io/football-analytics/Projects/Player-Style-Finder/) |
| 🎯 [**Football xG ML Studio**](Projects/Football-xG-ML-Studio/) | Train an Expected Goals (xG) ML model from scratch with spatial freeze-frame features, simulate live shots, and explore all World Cup 2022 players | 1,430 WC 2022 non-penalty shots (64 matches) · 9 features incl. defenders in shot triangle & GK distance · 0.837 ROC-AUC / 0.0694 Brier vs. StatsBomb 0.851 / 0.0672 · calibration curve · [**open the tool**](https://syedhammad07.github.io/football-analytics/Projects/Football-xG-ML-Studio/) |
| ⚡ [**25 Hz Tracking: Pitch Control & Sprint Lab**](Projects/Pitch-Control-Tracking-Lab/) | Synchronized 2017 UCL Final goal replays (all 5 goals, Juventus 1–4 Real Madrid) with live Pitch Control & defender separation, plus 90-min 25 Hz sprint load & glitch audits | All 5 goals of the 2017 UCL Final (Ronaldo ×2, Mandžukić, Casemiro, Asensio) · 141,156 frames at 25 Hz (Metrica Sample Game 2) · 1,171 optical glitches cleaned · [**open the tool**](https://syedhammad07.github.io/football-analytics/Projects/Pitch-Control-Tracking-Lab/) |
| 🏟️ [**PitchScope — Full-Stack Football Telemetry & Scouting**](Projects/PitchScope/) | Full-stack FastAPI + React 19 scouting & tactical intelligence platform covering all 8 pitch roles with `xT`, `PAdj`, Game-State Splits, Pass Sonar, Match Passing Networks, K-Means archetypes, Best XI, and 18 broadcast competition themes | 5,867 players · 573 matches · 14,767 shots · 206,046 events · 18 leagues & international tournaments (44 editions) · Official EPL White + `#37003c` light mode · [project](Projects/PitchScope/) · [methodology](Projects/PitchScope/METHODOLOGY.md) |

## Highlights

### PitchScope — Full-Stack Football Telemetry, Tactical Analytics & Scouting Platform

[![PitchScope Premier League light mode overview](Projects/PitchScope/docs/screenshots/epl-light-overview.png)](Projects/PitchScope/)

- Full-stack **FastAPI + SQLAlchemy 2.0 + React 19 + TypeScript** scouting platform covering **all 8 canonical positions** (`GK` to `ST`) across **5,867 players**, **573 matches**, **14,767 shots**, and **206,046 verified pitch events** spanning **18 leagues & international tournaments** (44 editions, zero league cups, zero fabricated metrics).
- Built **Expected Threat (`xT`) `12×8` pitch grids**, **12-sector Pass Sonar**, **5-Lane & Zone 14 footprints**, **Chance & Assist vectors**, **Match Story xG races & team passing networks**, **StatsBomb `PAdj` defensive metrics**, and **Drawing/Leading/Trailing game-state splits**.
- Includes **K-Means playing-style archetypes**, **Cosine Similarity** lookalikes, a **2D Moneyball Scatter Explorer**, **Best XI (`4-3-3` / `4-2-3-1` / `3-4-2-1`)**, **Team Recruitment Gaps**, persistent SQLite **Watchlist**, **1-click `1200×675` PNG scouting cards**, and **18 adaptive broadcast competition themes** (including an official Premier League White + `#37003c` mode).

**➡️ [Open the project](Projects/PitchScope/)** · [Methodology](Projects/PitchScope/METHODOLOGY.md) · [Reproducible seeder](Projects/PitchScope/backend/scripts/seed_database.py)

### 25 Hz Football Tracking: Pitch Control & Sprint Load Lab

[![25 Hz Pitch Control goal replay and raw vs Savitzky-Golay speed audit](Projects/Pitch-Control-Tracking-Lab/figures/tracking_highlight.png)](https://syedhammad07.github.io/football-analytics/Projects/Pitch-Control-Tracking-Lab/)

- Processed **141,156 frames (94.1 minutes)** of real **25 Hz optical tracking data** (all 22 players + ball) from Metrica Sports Sample Game 2 into real FIFA pitch meters (`105m × 68m`).
- Built a signal-cleaning pipeline that detected and removed **1,171 optical tracking teleport spikes (>11.5 m/s)** before applying a **7-frame Savitzky-Golay velocity filter**.
- Quantified full-match physical output across all **26 players**: Home covered **110.4 km** vs Away **104.0 km**; **Home #5** led total distance (**11.87 km**, **946 m** HSR) and **Home #7** led sprinting (**164 m** >7.0 m/s).
- Shipped as a 3-tab browser studio featuring **all 5 goals of the 2017 UCL Final (`Juventus 1–4 Real Madrid`)** with zoomed Pitch Control, live nearest-defender separation rulers, and xG/tactical breakdowns—plus a sortable **90-minute sprint leaderboard** and **raw vs. filtered speed audit**.

**➡️ [Open the live tool](https://syedhammad07.github.io/football-analytics/Projects/Pitch-Control-Tracking-Lab/)** · [Open the project](Projects/Pitch-Control-Tracking-Lab/) · [Tracking pipeline](Projects/Pitch-Control-Tracking-Lab/analyze_tracking.py)

### Football Expected Goals (xG) ML Studio

[![xG heatmap and held-out calibration curve vs StatsBomb](Projects/Football-xG-ML-Studio/figures/xg_ml_highlight.png)](https://syedhammad07.github.io/football-analytics/Projects/Football-xG-ML-Studio/)

- Trained an Expected Goals (xG) model from scratch on **1,430 non-penalty shots** across all **64 FIFA World Cup 2022 matches**, split by `match_id` so shots from the same game never leak between train and test.
- Adding **spatial freeze-frame features**—counting defenders inside the shot-to-goal triangle and measuring goalkeeper distance off the line—jumped held-out performance from **0.803 → 0.837 ROC-AUC** and cut Brier Score from **0.0737 → 0.0694**.
- That puts a 9-feature open-data **Logistic Regression** within **0.014 ROC-AUC** and **0.0022 Brier** of StatsBomb's commercial xG (**0.851 / 0.0672**), while beating Gradient Boosting (**0.0737 Brier**) on calibration.
- Shipped as an interactive 3-tab web tool: simulate live shots on an **xG heatmap**, inspect **calibration & feature impact**, and search every World Cup 2022 player.

**➡️ [Open the live tool](https://syedhammad07.github.io/football-analytics/Projects/Football-xG-ML-Studio/)** · [Open the project](Projects/Football-xG-ML-Studio/) · [Training script](Projects/Football-xG-ML-Studio/train_xg.py)

### Xabi Alonso's Leverkusen 2023-24

[![Defeats in 10,000 simulated seasons](Managers/Xabi-Alonso-23-24/reports/figures/12_simulated_defeats.png)](Managers/Xabi-Alonso-23-24/)

- I replayed all 34 league matches **10,000 times** from the xG of every shot. Leverkusen went unbeaten in **29** of those seasons, about **1 in 345**.
- Their chances were worth **75 points**. They took **90**.
- They had the better chances in **29 of 34** games, so the title was deserved. Going unbeaten took finishing **16 goals above xG** and three draws rescued in stoppage time.
- The build-up runs through **Xhaka**: he took the ball into midfield more than anyone (83 times).

**➡️ [Open the project](Managers/Xabi-Alonso-23-24/)** · [Read the article](Managers/Xabi-Alonso-23-24/docs/ARTICLE.md) · [One-page build-up report](Managers/Xabi-Alonso-23-24/reports/Leverkusen_build_up_one_page.pdf)

### Chelsea 2016-17: From 10th to Champions

[![Before and after the switch to a back three](Premier-League/Chelsea-2016-17-Conte/reports/figures/04_before_after_switch.png)](Premier-League/Chelsea-2016-17-Conte/)

- Conte's back three cut the chances Chelsea conceded from **0.96 to 0.72 xG per game**.
- It didn't make them more dangerous: **1.64 xG per game** before the switch and **1.64** after.
- On chances alone they were the **2nd-best** team (76 expected points, behind Man City). They won by finishing **+21.6 goals** above their xG, almost double any rival.

**➡️ [Open the project](Premier-League/Chelsea-2016-17-Conte/)** · [Read the article](Premier-League/Chelsea-2016-17-Conte/docs/ARTICLE.md) · [Findings log](Premier-League/Chelsea-2016-17-Conte/docs/results.md)

### Leicester City 2015-16 Miracle

[![Points vs expected points](Premier-League/Leicester-City-2015-16-Miracle/reports/figures/01_points_vs_expected_points.png)](Premier-League/Leicester-City-2015-16-Miracle/)

- Their chances were worth a **4th-place** total (66 points); they won the league with **81**.
- **42% possession**, but **67%** of their shots came within 15 seconds of winning the ball.
- **Vardy and Mahrez** were 1st and 2nd for goals + assists; **Kanté** was 1st for tackles, interceptions and ball recoveries.
- They spent the **12th-most** that summer (~£27m); Man City spent £154m and finished 15 points behind.
- Ranieri kept Pearson's direct style (the same number of passes) but it produced **48% more xG**.

**➡️ [Open the project](Premier-League/Leicester-City-2015-16-Miracle/)** · [Read the article](Premier-League/Leicester-City-2015-16-Miracle/docs/ARTICLE.md) · [Findings log](Premier-League/Leicester-City-2015-16-Miracle/docs/results.md) · [Chart gallery](Premier-League/Leicester-City-2015-16-Miracle/reports/figures/README.md)

## Repository structure

```
football-analytics/
├── README.md                          ← you are here
├── Premier-League/                   ← Premier League projects
│   ├── README.md
│   ├── Leicester-City-2015-16-Miracle/ ← article, notebooks, charts, findings
│   └── Chelsea-2016-17-Conte/          ← report, notebooks, charts, findings
├── Managers/                          ← projects about a manager's ideas
│   ├── README.md
│   └── Xabi-Alonso-23-24/              ← Leverkusen 2023/24: article, one-page report, charts
├── Players/                           ← projects about one player
│   ├── README.md
│   ├── Yaya-Toure-Man-City/            ← was Yaya Touré under-rated? report + model
│   ├── David-Silva-Man-City/           ← David Silva: the most under-rated great? report + model
│   ├── Christian-Eriksen-Spurs/        ← Christian Eriksen: the most productive midfielder nobody talks about?
│   └── Ilkay-Gundogan-Man-City/        ← The Quiet Captain: Gündoğan season by season (magazine)
├── Projects/                          ← interactive pages and tools
│   ├── Midfield-Matchup/               ← compare any two Premier League midfielders
│   ├── Scout-Finder/                   ← find a cheaper player with the same numbers
│   ├── Transfer-Report-Card/           ← was the signing worth the fee? (page, pipeline, backtest)
│   ├── Player-Style-Finder/            ← players who play alike, with ML on StatsBomb data (site, pipeline, tests)
│   ├── Football-xG-ML-Studio/          ← Expected Goals (xG) ML model, shot simulator & WC 2022 explorer (site, scikit-learn, Streamlit)
│   ├── Pitch-Control-Tracking-Lab/     ← 25 Hz optical tracking: Pitch Control goal replays, sprint load & glitch audit (site, SciPy)
│   └── PitchScope/                     ← Full-stack football telemetry, xT/PAdj/Game States & ML scouting platform (FastAPI, React 19, TypeScript)
├── src/football_analytics/            ← shared code
│   ├── data.py                        ← download StatsBomb open data
│   ├── clean.py                       ← clean events, compute minutes played
│   ├── pl_stats.py                    ← parse Premier League (Opta) stats
│   ├── understat.py                   ← download Understat shot and player data
│   └── viz.py                         ← shared chart helpers
├── docs/
│   ├── dataset.md                     ← data dictionary, cleaning log, validation
│   └── decisions/                     ← repo-wide decision records
├── data/                              ← raw/ and processed/ are rebuilt locally (git-ignored)
├── requirements.txt
└── pyproject.toml
```

## Setup

```bash
git clone https://github.com/syedhammad07/football-analytics.git
cd football-analytics
python -m venv .venv
source .venv/bin/activate              # Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
pip install -e .                       # makes src/football_analytics importable

python -m football_analytics.data 2 27 # download Premier League 2015/16 (~4 min)
python -m football_analytics.clean     # clean events, compute minutes played (~15 s)
python -m football_analytics.understat # download Understat shots, 2014/15 to 2016/17 (~5 s)
python -m football_analytics.data 9 281 # download Bundesliga 2023/24, Leverkusen's matches (~20 s)
```

Then open a project folder and follow its README.

## Data

- [StatsBomb Open Data](https://github.com/statsbomb/open-data): free event data for non-commercial use with attribution.
- [Premier League stats](https://www.premierleague.com/en/stats) (Opta): season totals, used where StatsBomb has no data.
- [Understat](https://understat.com) shot data (via [a public copy](https://github.com/douglasbc/scraping-understat-dataset)): xG for every shot from 2014/15.

See [`docs/dataset.md`](docs/dataset.md) for the data dictionary and cleaning log.

## Progress

Tracked on my GitHub Project board **Portfolio** (Area: Football analytics).

## Acknowledgements

Event data provided by [StatsBomb](https://statsbomb.com/) Open Data.
