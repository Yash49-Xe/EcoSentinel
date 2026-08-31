"""
EcoSentinel FastAPI Backend
============================
Environmental incident monitoring — B2G Geospatial Intelligence Platform

Run:
    cd backend
    uvicorn main:app --reload --port 8000

Docs:
    http://localhost:8000/docs   (Swagger UI)
    http://localhost:8000/redoc  (ReDoc)
"""
from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from routers.incidents import router as incidents_router
from routers.alerts import router as alerts_router

# ── Bootstrap ─────────────────────────────────────────────────────────────────
load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("ecosentinel")


# ── Lifespan (startup / shutdown hooks) ───────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("🛰️  EcoSentinel API starting — SMS_PROVIDER=%s", os.getenv("SMS_PROVIDER", "mock"))
    yield
    log.info("🛰️  EcoSentinel API shutting down.")


# ── App factory ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="EcoSentinel API",
    description=(
        "Automated B2G Geospatial Intelligence — environmental incident "
        "detection, protected zone violation analysis, and CAP alert dispatch."
    ),
    version="1.0.0",
    contact={"name": "EcoSentinel Platform", "email": "admin@ecosentinel.gov.in"},
    license_info={"name": "Government Open Data License v1.0"},
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
# Allows the Vite dev server (port 5173) and any deployed frontend to connect.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",    # Vite dev server
        "http://localhost:3000",    # CRA / alternate dev
        "http://127.0.0.1:5173",
        "*",                        # TODO: restrict in production
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(incidents_router)
app.include_router(alerts_router)


# ── Health / root ─────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"], summary="API health check")
def root():
    return JSONResponse({
        "service": "EcoSentinel API",
        "status": "operational",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "sms_provider": os.getenv("SMS_PROVIDER", "mock"),
        "docs": "/docs",
    })


@app.get("/health", tags=["Health"], summary="Liveness probe")
def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}
