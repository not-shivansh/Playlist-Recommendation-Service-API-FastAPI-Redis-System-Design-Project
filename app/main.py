"""
🎵 Playlist & Recommendation Service API

FastAPI application entry-point.
Wires up all layers: database, cache, rate limiter, notifications, routes.
"""

from __future__ import annotations

import logging
import os

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.cache.redis_cache import CacheManager
from app.database import SessionLocal, init_db
from app.middleware.rate_limiter import RateLimiterMiddleware
from app.notifications.email_notifier import EmailNotifier
from app.notifications.observer import EventManager, EventType
from app.notifications.push_notifier import PushNotifier
from app.repositories.song_repo import seed_songs
from app.routes.playlist_routes import init_playlist_routes, router as playlist_router
from app.routes.recommendation_routes import (
    init_recommendation_routes,
    router as recommendation_router,
)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-24s │ %(levelname)-5s │ %(message)s",
    datefmt="%H:%M:%S",
)

# ---------------------------------------------------------------------------
# Eager initialization (runs on import — works with TestClient & uvicorn)
# ---------------------------------------------------------------------------

# 1. Database
init_db()
_db = SessionLocal()
try:
    seed_songs(_db)
finally:
    _db.close()

# 2. Cache
cache = CacheManager()

# 3. Notifications (Observer pattern)
event_manager = EventManager()
_email_notifier = EmailNotifier()
_push_notifier = PushNotifier()
for _et in EventType:
    event_manager.subscribe(_et, _email_notifier)
    event_manager.subscribe(_et, _push_notifier)

# 4. Inject into routes
init_playlist_routes(cache, event_manager)
init_recommendation_routes(cache)

logging.getLogger("app").info("🚀 Startup complete — all systems go!")

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title="🎵 Playlist & Recommendation Service API",
    description=(
        "A mini Spotify backend providing playlist management, "
        "personalized song recommendations, Redis caching, "
        "and token-bucket rate limiting.\n\n"
        "**Design Patterns**: Strategy · Observer · Repository · Cache-Aside"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------

app.add_middleware(RateLimiterMiddleware)

# ---------------------------------------------------------------------------
# Static Files
# ---------------------------------------------------------------------------

_static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
app.mount("/static", StaticFiles(directory=_static_dir), name="static")

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

app.include_router(playlist_router)
app.include_router(recommendation_router)


@app.get("/", tags=["Health"], include_in_schema=False)
def root():
    """Serve the frontend SPA."""
    return FileResponse(os.path.join(_static_dir, "index.html"))


@app.get("/health", tags=["Health"])
def health():
    """Health check endpoint."""
    return {"status": "healthy"}
