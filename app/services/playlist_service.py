"""
Playlist business-logic service.

Orchestrates the repository, cache, and event notifications.
Follows Single Responsibility — only playlist operations live here.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.cache.redis_cache import CacheManager
from app.notifications.observer import EventManager, EventType
from app.repositories.playlist_repo import PlaylistRepository


class PlaylistService:
    """Facade over playlist persistence + caching + events."""

    def __init__(
        self,
        db: Session,
        cache: CacheManager,
        event_manager: EventManager,
    ) -> None:
        self._repo = PlaylistRepository(db)
        self._cache = cache
        self._events = event_manager

    # -- Helpers -------------------------------------------------------------

    @staticmethod
    def _cache_key(playlist_id: str) -> str:
        return f"playlist:{playlist_id}"

    # -- CRUD ----------------------------------------------------------------

    def create_playlist(self, data: Dict[str, Any]) -> Dict[str, Any]:
        playlist = self._repo.create(data)
        result = playlist.to_dict()
        self._cache.set(self._cache_key(playlist.id), result)
        self._events.notify(EventType.PLAYLIST_CREATED, result)
        return result

    def get_playlist(self, playlist_id: str) -> Optional[Dict[str, Any]]:
        # Cache-aside: check cache first
        cached = self._cache.get(self._cache_key(playlist_id))
        if cached is not None:
            return cached

        playlist = self._repo.get_by_id(playlist_id)
        if not playlist:
            return None
        result = playlist.to_dict()
        self._cache.set(self._cache_key(playlist_id), result)
        return result

    def get_all_playlists(self) -> List[Dict[str, Any]]:
        return [p.to_dict() for p in self._repo.get_all()]

    def get_user_playlists(self, user_id: str) -> List[Dict[str, Any]]:
        return [p.to_dict() for p in self._repo.get_by_user_id(user_id)]

    def update_playlist(
        self, playlist_id: str, data: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        playlist = self._repo.update(playlist_id, data)
        if not playlist:
            return None
        result = playlist.to_dict()
        # Invalidate + refresh cache
        self._cache.invalidate(self._cache_key(playlist_id))
        self._cache.set(self._cache_key(playlist_id), result)
        self._events.notify(EventType.PLAYLIST_UPDATED, result)
        return result

    def delete_playlist(self, playlist_id: str) -> bool:
        deleted = self._repo.delete(playlist_id)
        if deleted:
            self._cache.invalidate(self._cache_key(playlist_id))
        return deleted

    # -- Song management -----------------------------------------------------

    def add_song_to_playlist(
        self, playlist_id: str, song_id: str
    ) -> Optional[Dict[str, Any]]:
        playlist = self._repo.add_song(playlist_id, song_id)
        if not playlist:
            return None
        result = playlist.to_dict()
        self._cache.invalidate(self._cache_key(playlist_id))
        self._cache.set(self._cache_key(playlist_id), result)
        self._events.notify(EventType.SONG_ADDED, {
            "playlist_id": playlist_id,
            "song_id": song_id,
            "playlist": result,
        })
        return result

    def remove_song_from_playlist(
        self, playlist_id: str, song_id: str
    ) -> Optional[Dict[str, Any]]:
        playlist = self._repo.remove_song(playlist_id, song_id)
        if not playlist:
            return None
        result = playlist.to_dict()
        self._cache.invalidate(self._cache_key(playlist_id))
        self._cache.set(self._cache_key(playlist_id), result)
        return result
