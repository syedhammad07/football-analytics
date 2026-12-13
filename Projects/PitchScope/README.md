# PitchScope

**[Open PitchScope Live](https://pitchscope-app-production.up.railway.app)** — explore player telemetry, shotmaps, Expected Threat, possession-adjusted stats, and scouting tools directly in your browser.

A football player analysis and scouting web app built with FastAPI, SQLite, React, and TypeScript.

The idea was simple: instead of another table of goals and assists, build one place where you can pick any player — goalkeeper to striker — and answer the questions people actually argue about:
- Did they really play well, or were they just finishing hot?
- How much defending are they actually doing once you adjust for their team's possession?
- Where on the pitch do they create danger, and how does their output change when chasing a game vs holding a lead?
- Who plays a similar style across other leagues, and were they worth their transfer fee?

Every number comes from real StatsBomb Open Data event coordinates and live Transfermarkt lookups. Nothing is simulated, and whenever a stat isn't in the open data (like true Post-Shot xG for goalkeepers), the app says so clearly instead of making something up.

---

## Screenshots

Switching competitions changes the entire colour scheme of the app to match that league or tournament — including a white-and-purple light mode for the Premier League inspired by the official PL app, and darker broadcast palettes for La Liga, Bundesliga, Serie A, Ligue 1, Champions League, World Cup, Euro, Copa América, AFCON, MLS, and more.

| Premier League (White + `#37003c` Purple) | La Liga — Multi-Season Player View |
| :---: | :---: |
| ![Premier League Overview](docs/screenshots/epl-light-overview.png) | ![La Liga Lionel Messi](docs/screenshots/laliga-messi-events.png) |

| Possession-Adjusted (`PAdj`) & Game-State Splits | Downloadable `1200×675` PNG Scouting Card |
| :---: | :---: |
| ![Bundesliga PAdj and Game States](docs/screenshots/bundesliga-padj-states.png) | ![Scouting Card Export](docs/screenshots/scouting-card-export.png) |

---

## What's in the database

Built from StatsBomb Open Data (strictly leagues and international/continental tournaments — no domestic league cups):

- **5,867 players** across **18 competitions** and **44 seasons/editions**
- **573 matches**, **14,767 shots**, and **206,046 pitch events** with exact coordinates
- **Leagues:** Premier League (`2003/04`, `2015/16`), La Liga (`2014/15`, `2015/16`, `2018/19`, `2019/20`, `2020/21`), 1. Bundesliga (`2015/16`, `2023/24`), Serie A (`2015/16`), Ligue 1 (`2021/22`, `2022/23`), MLS (`2023`), Indian Super League (`2021/22`), FA WSL (`2023/24`), Liga F (`2023/24`), NWSL (`2023`), Frauen-Bundesliga (`2023/24`)
- **International & Continental Tournaments:** UEFA Champions League Finals (`1999/00–2018/19`), UEFA Euro (`2020`, `2024`), FIFA World Cup (`1970`, `1986`, `2018`, `2022`), Copa América (`2024`), AFCON (`2023`), FIFA Women's World Cup (`2023`), UEFA Women's Euro (`2022`, `2025`)

---

## What you can do in the app

- **Player Overview & Role Metrics:** Works for all 8 positions (`GK`, `CB`, `FB`, `CDM`, `CM`, `CAM`, `W`, `ST`). You can also override a player's role to see how they grade in another position.
- **Shotmaps & Shooting Heatmaps:** Plot every shot at its real `(x, y)` coordinates, filter by outcome/half/venue/match, and switch between shot frequency, goal locations, and xG-weighted KDE heatmaps.
- **Spatial Events, Pass Sonar & Expected Threat (`xT`):** See a player's 12-direction Pass Sonar, 5-lane pitch footprint, Zone 14 touches, key-pass/assist arrows, and a `12×8` Expected Threat (`xT`) grid splitting Pass xT from Carry xT.
- **PAdj & Game-State Splits:** Normalizes tackles, interceptions, pressures, clearances, and recoveries for team possession (so defenders on 65%-possession teams aren't unfairly penalized), and breaks output down by `Drawing`, `Leading`, and `Trailing`.
- **Match Story Modal:** Click **Story** on any match in a player's log to see the minute-by-minute xG race, both teams' shots on one pitch, average player positions & passing networks, and top performers.
- **Expectations, Form & Career Peak:** Positional peer percentiles and radar charts, rolling match form, best 5/10/20-match stretches, and a season-by-season career timeline.
- **Financial & Transfer Value:** Live Transfermarkt sync for transfer fees, market-value history, and cost per 90 / appearance.
- **Scouting, ML & Team Analysis:** K-Means playing-style groups, Cosine Similarity lookalike search, a 2D scatter explorer with median crosshairs, an automatic Best XI (`4-3-3`, `4-2-3-1`, `3-4-2-1`), squad depth & recruitment gap checks, a saved SQLite watchlist, shareable URLs, and 1-click PNG scouting cards.

---

## How to run it locally

You'll need **Python 3.12+** (with [`uv`](https://docs.astral.sh/uv/)) and **Node.js 20+**.

### 1. Backend & database
```bash
cd backend
uv sync

# Fast starter dataset (3 competitions, ~30 seconds)
uv run python scripts/seed_database.py --quick

# Or pull all 18 competitions / 44 editions (~3-4 minutes)
uv run python scripts/seed_database.py

# Start the API on http://127.0.0.1:8000
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

Open **http://127.0.0.1:5173** and press **`⌘K`** (or **`/`**) to search players.

### Tests & build
```bash
cd backend && uv run pytest -v
cd frontend && npm run build
```

---

## Notes & credits

- Event and shot data comes from [StatsBomb Open Data](https://github.com/statsbomb/open-data) (free for non-commercial use with attribution).
- Transfer history and market values are pulled on demand from Transfermarkt.
- Exact formulas and caveats are documented in [METHODOLOGY.md](METHODOLOGY.md).
- Module breakdowns live in [backend/README.md](backend/README.md) and [frontend/README.md](frontend/README.md).
