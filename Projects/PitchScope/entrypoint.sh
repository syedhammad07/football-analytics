#!/bin/sh
set -e

cd /app/backend

# Ensure SQLite tables exist on the persistent volume
uv run --no-sync python -c "from app.core.database import init_db; init_db()"

# If the persistent database is empty (first boot), seed starter competitions quickly
# in the background, followed by the full 18-competition dataset.
NEEDS_SEED=$(uv run --no-sync python -c "
from sqlalchemy import func, select
from app.core.database import SessionLocal
from app.models.entities import Player
with SessionLocal() as db:
    cnt = db.execute(select(func.count()).select_from(Player)).scalar() or 0
    print('yes' if cnt == 0 else 'no')
")

if [ "$NEEDS_SEED" = "yes" ]; then
    echo "[PitchScope] Empty database detected — starting background StatsBomb seed..."
    (
        uv run --no-sync python scripts/seed_database.py --quick || true
        uv run --no-sync python scripts/seed_database.py || true
        echo "[PitchScope] Full StatsBomb seed completed."
    ) &
fi

exec uv run --no-sync uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
