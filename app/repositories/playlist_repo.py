"""
Playlist repository — SQLite-backed implementation.
"""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.playlist import PlaylistORM
from app.repositories.base import Repository


class PlaylistRepository(Repository):
    """Concrete repository for playlist CRUD against SQLite."""

    def __init__(self, db: Session) -> None:
        self._db = db

    # -- Read ----------------------------------------------------------------

    def get_by_id(self, entity_id: str) -> Optional[PlaylistORM]:
        return self._db.query(PlaylistORM).filter(PlaylistORM.id == entity_id).first()

    def get_all(self) -> List[PlaylistORM]:
        return self._db.query(PlaylistORM).all()

    def get_by_user_id(self, user_id: str) -> List[PlaylistORM]:
        return (
            self._db.query(PlaylistORM)
            .filter(PlaylistORM.user_id == user_id)
            .all()
        )

    # -- Create --------------------------------------------------------------

    def create(self, entity: Dict[str, Any]) -> PlaylistORM:
        playlist = PlaylistORM(
            id=str(uuid.uuid4()),
            name=entity["name"],
            user_id=entity["user_id"],
            song_ids=json.dumps(entity.get("song_ids", [])),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )
        self._db.add(playlist)
        self._db.commit()
        self._db.refresh(playlist)
        return playlist

    # -- Update --------------------------------------------------------------

    def update(self, entity_id: str, data: Dict[str, Any]) -> Optional[PlaylistORM]:
        playlist = self.get_by_id(entity_id)
        if not playlist:
            return None

        if "name" in data and data["name"] is not None:
            playlist.name = data["name"]
        if "song_ids" in data:
            playlist.set_song_ids(data["song_ids"])

        playlist.updated_at = datetime.now(UTC)
        self._db.commit()
        self._db.refresh(playlist)
        return playlist

    # -- Delete --------------------------------------------------------------

    def delete(self, entity_id: str) -> bool:
        playlist = self.get_by_id(entity_id)
        if not playlist:
            return False
        self._db.delete(playlist)
        self._db.commit()
        return True

    # -- Songs ---------------------------------------------------------------

    def add_song(self, playlist_id: str, song_id: str) -> Optional[PlaylistORM]:
        playlist = self.get_by_id(playlist_id)
        if not playlist:
            return None
        songs = playlist.get_song_ids()
        if song_id not in songs:
            songs.append(song_id)
            playlist.set_song_ids(songs)
            playlist.updated_at = datetime.now(UTC)
            self._db.commit()
            self._db.refresh(playlist)
        return playlist

    def remove_song(self, playlist_id: str, song_id: str) -> Optional[PlaylistORM]:
        playlist = self.get_by_id(playlist_id)
        if not playlist:
            return None
        songs = playlist.get_song_ids()
        if song_id in songs:
            songs.remove(song_id)
            playlist.set_song_ids(songs)
            playlist.updated_at = datetime.now(UTC)
            self._db.commit()
            self._db.refresh(playlist)
        return playlist
