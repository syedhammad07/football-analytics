import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router as api_router
from app.core.config import settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Modular football player analytics, performance evaluation, spatial visualisation, "
        "and scouting platform API."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
def healthcheck():
    return {"status": "ok", "app": settings.app_name, "version": settings.app_version}


# Serve built React frontend in single-container production deployments (e.g. Railway)
_default_dist = Path(__file__).resolve().parents[3] / "frontend" / "dist"
_frontend_dist = Path(os.getenv("FRONTEND_DIST_DIR", str(_default_dist)))

if _frontend_dist.is_dir() and (_frontend_dist / "index.html").is_file():
    _assets_dir = _frontend_dist / "assets"
    if _assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(_assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/") or full_path == "api":
            raise HTTPException(status_code=404, detail="API endpoint not found")
        candidate = (_frontend_dist / full_path).resolve()
        if full_path and candidate.is_file() and _frontend_dist.resolve() in candidate.parents:
            return FileResponse(str(candidate))
        return FileResponse(str(_frontend_dist / "index.html"))
