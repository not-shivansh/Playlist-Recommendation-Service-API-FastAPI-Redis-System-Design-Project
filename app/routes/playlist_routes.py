"""
Playlist API routes.

Endpoints:
    POST   /playlists                        → Create playlist
    GET    /playlists                        → List all playlists
    GET    /playlists/{id}                   → Get playlist by ID
    PUT    /playlists/{id}                   → Update playlist
    DELETE /playlists/{id}                   → Delete playlist
    POST   /playlists/{id}/songs/{song_id}   → Add song
    DELETE /playlists/{id}/songs/{song_id}   → Remove song
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.cache.redis_cache import CacheManager
from app.database import get_db
from app.models.playlist import PlaylistCreateRequest, PlaylistUpdateRequest
from app.models.response import APIResponse
from app.notifications.observer import EventManager
from app.services.playlist_service import PlaylistService

router = APIRouter(prefix="/playlists", tags=["Playlists"])

# Singletons wired up in main.py and stored here
_cache: CacheManager | None = None
_event_manager: EventManager | None = None


def init_playlist_routes(cache: CacheManager, event_manager: EventManager) -> None:
    """Called once at startup to inject shared dependencies."""
    global _cache, _event_manager
    _cache = cache
    _event_manager = event_manager


def _service(db: Session) -> PlaylistService:
    assert _cache is not None and _event_manager is not None
    return PlaylistService(db, _cache, _event_manager)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.post("", response_model=APIResponse, status_code=201)
def create_playlist(body: PlaylistCreateRequest, db: Session = Depends(get_db)):
    """Create a new playlist."""
    svc = _service(db)
    result = svc.create_playlist(body.model_dump())
    return APIResponse(success=True, message="Playlist created", data=result)


@router.get("", response_model=APIResponse)
def list_playlists(user_id: str | None = None, db: Session = Depends(get_db)):
    """List all playlists, optionally filtered by user_id."""
    svc = _service(db)
    if user_id:
        data = svc.get_user_playlists(user_id)
    else:
        data = svc.get_all_playlists()
    return APIResponse(success=True, message="Playlists fetched", data=data)


@router.get("/{playlist_id}", response_model=APIResponse)
def get_playlist(playlist_id: str, db: Session = Depends(get_db)):
    """Get a single playlist by ID (cache-aside)."""
    svc = _service(db)
    result = svc.get_playlist(playlist_id)
    if not result:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return APIResponse(success=True, message="Playlist fetched", data=result)


@router.put("/{playlist_id}", response_model=APIResponse)
def update_playlist(
    playlist_id: str,
    body: PlaylistUpdateRequest,
    db: Session = Depends(get_db),
):
    """Update playlist name."""
    svc = _service(db)
    result = svc.update_playlist(playlist_id, body.model_dump(exclude_none=True))
    if not result:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return APIResponse(success=True, message="Playlist updated", data=result)


@router.delete("/{playlist_id}", response_model=APIResponse)
def delete_playlist(playlist_id: str, db: Session = Depends(get_db)):
    """Delete a playlist."""
    svc = _service(db)
    deleted = svc.delete_playlist(playlist_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return APIResponse(success=True, message="Playlist deleted")


@router.post("/{playlist_id}/songs/{song_id}", response_model=APIResponse)
def add_song(playlist_id: str, song_id: str, db: Session = Depends(get_db)):
    """Add a song to a playlist."""
    svc = _service(db)
    result = svc.add_song_to_playlist(playlist_id, song_id)
    if not result:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return APIResponse(success=True, message="Song added to playlist", data=result)


@router.delete("/{playlist_id}/songs/{song_id}", response_model=APIResponse)
def remove_song(playlist_id: str, song_id: str, db: Session = Depends(get_db)):
    """Remove a song from a playlist."""
    svc = _service(db)
    result = svc.remove_song_from_playlist(playlist_id, song_id)
    if not result:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return APIResponse(success=True, message="Song removed from playlist", data=result)
