"""
Recommendation API routes.

Endpoints:
    GET /recommendations              → Get recommendations (choose strategy)
    GET /recommendations/personalized → Personalized recommendations (content-based)
    GET /songs                       → Browse the song catalog
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.cache.redis_cache import CacheManager
from app.database import get_db
from app.models.response import APIResponse
from app.repositories.song_repo import SongRepository
from app.services.recommendation.engine import STRATEGY_MAP, RecommendationEngine

router = APIRouter(tags=["Recommendations"])

_cache: CacheManager | None = None


def init_recommendation_routes(cache: CacheManager) -> None:
    """Called once at startup to inject the cache."""
    global _cache
    _cache = cache


# ---------------------------------------------------------------------------
# Song catalog
# ---------------------------------------------------------------------------


@router.get("/songs", response_model=APIResponse)
def list_songs(
    genre: str | None = None,
    db: Session = Depends(get_db),
):
    """Browse the song catalog, optionally filtered by genre."""
    repo = SongRepository(db)
    if genre:
        songs = repo.get_by_genre(genre)
    else:
        songs = repo.get_all()
    return APIResponse(
        success=True,
        message=f"{len(songs)} songs found",
        data=[s.to_dict() for s in songs],
    )


# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------


@router.get("/recommendations", response_model=APIResponse)
def get_recommendations(
    user_id: str = Query(..., description="User ID to get recommendations for"),
    strategy: str = Query("popularity", description=f"Strategy: {list(STRATEGY_MAP.keys())}"),
    n: int = Query(10, ge=1, le=50, description="Number of songs to return"),
    db: Session = Depends(get_db),
):
    """
    Get song recommendations using the chosen strategy.

    Strategies:
    - **popularity** — Top trending songs
    - **content_based** — Based on your playlist genres/artists
    - **collaborative** — Based on similar users' playlists
    """
    assert _cache is not None
    cache_key = f"recommendations:{user_id}:{strategy}:{n}"
    cached = _cache.get(cache_key)
    if cached is not None:
        return APIResponse(
            success=True,
            message=f"Recommendations ({strategy}) — from cache",
            data=cached,
        )

    try:
        engine = RecommendationEngine(strategy_name=strategy)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    songs = engine.get_recommendations(db, user_id, n)
    result = [s.to_dict() for s in songs]

    _cache.set(cache_key, result)
    return APIResponse(
        success=True,
        message=f"Recommendations ({strategy})",
        data=result,
    )


@router.get("/recommendations/personalized", response_model=APIResponse)
def get_personalized_recommendations(
    user_id: str = Query(..., description="User ID"),
    n: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """
    Personalized recommendations using content-based strategy.

    Analyzes the user's existing playlists and recommends songs from
    matching genres and artists.
    """
    assert _cache is not None
    cache_key = f"recommendations:{user_id}:personalized:{n}"
    cached = _cache.get(cache_key)
    if cached is not None:
        return APIResponse(
            success=True,
            message="Personalized recommendations — from cache",
            data=cached,
        )

    engine = RecommendationEngine(strategy_name="content_based")
    songs = engine.get_recommendations(db, user_id, n)
    result = [s.to_dict() for s in songs]

    _cache.set(cache_key, result)
    return APIResponse(
        success=True,
        message="Personalized recommendations",
        data=result,
    )
