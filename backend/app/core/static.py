"""
Serve the built React app from FastAPI so the whole product lives at one URL (simplest hosting setup).

Anything under /api is never swallowed by the SPA fallback, and file lookups are confined to the dist
directory (path traversal is rejected).
"""
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse


def find_dist() -> Path | None:
    candidates = [os.environ.get("FRONTEND_DIST"),
                  str(Path(__file__).resolve().parents[3] / "frontend" / "dist")]
    for c in candidates:
        if c and (Path(c) / "index.html").is_file():
            return Path(c).resolve()
    return None


def mount_frontend(app: FastAPI, dist: Path | None) -> bool:
    if dist is None:
        return False

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str):
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        target = (dist / full_path).resolve()
        if full_path and dist in target.parents and target.is_file():
            return FileResponse(target)
        return FileResponse(dist / "index.html")

    return True
