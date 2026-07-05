"""
CommunityVerse AI backend entrypoint.

Run locally:
    pip install -r requirements.txt
    cp .env.example .env   # then fill in GEMINI_API_KEY
    uvicorn main:app --reload --port 8000

Docs: http://localhost:8000/docs (auto-generated from app/schemas.py)
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.routers import auth, zones, alerts, dashboard, chat, simulate, plans, reports


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="CommunityVerse AI API",
    description="Decision Intelligence Platform backend — Digital Twin, Gemini reasoning, and simulation engine.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(zones.router)
app.include_router(alerts.router)
app.include_router(dashboard.router)
app.include_router(chat.router)
app.include_router(simulate.router)
app.include_router(plans.router)
app.include_router(reports.router)


@app.get("/api/health")
async def health_check():
    """Uptime probe for Cloud Run / load balancers."""
    return {"status": "ok", "environment": settings.environment}
