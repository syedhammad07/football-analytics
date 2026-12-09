# PitchScope Backend

FastAPI + SQLAlchemy 2.0 backend that pulls data from StatsBomb Open Data and Transfermarkt, stores it in SQLite (with WAL enabled), and runs all the football metrics.

## Where things live

- `app/providers/` — fetchers for StatsBomb Open Data, Transfermarkt, and Understat
- `app/services/ingestion.py` — syncs competitions/players, caches fetches, and runs data checks
- `app/analytics/` — deterministic metric engines:
  - `tactical.py` — Pass Sonar, 5-lane footprint, `12×8` xT grid, Match Story, Best XI, 2D Scatter
  - `context_adjusted.py` — per-match `PAdj` defending and `Drawing`/`Leading`/`Trailing` splits
  - `expectations.py` — positional peer percentiles and over/underperformance checks
  - `scouting_ml.py` & `scouting.py` — K-Means style groups, Cosine Similarity, and transfer recommender
  - `team_analysis.py` — 8-position squad depth and recruitment gaps
  - `financial.py` & `form_peak.py` — transfer value checks, rolling form, and career peaks
- `app/api/routes.py` — REST endpoints under `/api/*`
- `scripts/seed_database.py` — populates the local SQLite database from StatsBomb Open Data
- `tests/` — 15 pytest tests

## Running it

```bash
uv sync
uv run python scripts/seed_database.py --quick
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
uv run pytest -v
```
