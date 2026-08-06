"""HTTP API (usgs-npwgd) — Landmark API blueprint."""

from __future__ import annotations

import os
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

SERVICE_NAME = "usgs-npwgd"
VERSION = "0.1.0"


app = FastAPI(title=SERVICE_NAME, version=VERSION, description="Landmark usgs-npwgd service")


class RunRequest(BaseModel):
    payload: Optional[dict[str, Any]] = None


def _error(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"code": code, "message": message, "details": None})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": SERVICE_NAME, "version": VERSION}


@app.get("/version")
def version() -> dict[str, str]:
    return {"service": SERVICE_NAME, "version": VERSION, "api": "v1"}


@app.get("/metadata")
def metadata() -> dict[str, Any]:
    return {
        "service": SERVICE_NAME,
        "version": VERSION,
        "description": "Landmark usgs-npwgd service",
        "capabilities": ["run", "validate"],
    }


@app.get("/swagger")
def swagger() -> RedirectResponse:
    return RedirectResponse(url="/docs", status_code=302)


@app.post("/validate")
def validate() -> dict[str, Any]:
    return {"valid": True}


@app.post("/preview")
def preview() -> dict[str, Any]:
    return {"preview": True}


@app.post("/run")
def run(body: RunRequest | None = None) -> dict[str, Any]:
    """Execute domain CLI via subprocess."""
    import subprocess
    import sys

    payload = (body.payload if body else None) or {}
    cmd = payload.get("command")
    if not cmd:
        raise _error(400, "missing_command", "payload.command is required (argv list)")
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=str(REPO_ROOT))
    if proc.returncode != 0:
        raise _error(400, "run_failed", proc.stderr or proc.stdout or "command failed")
    return {"status": "ok", "stdout": proc.stdout[-4000:] if proc.stdout else None}



def main() -> None:
    import uvicorn

    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8080"))
    uvicorn.run("api.server:app", host=host, port=port, reload=False)
