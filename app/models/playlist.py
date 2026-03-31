"""
SQLAlchemy ORM models and Pydantic schemas for Playlist & Song entities.
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, Float, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase


# ---------------------------------------------------------------------------
# SQLAlchemy ORM Base
# ---------------------------------------------------------------------------

class Base(DeclarativeBase):
    """Declarative base for all ORM models."""
    pass


# ---------------------------------------------------------------------------
# ORM Models (SQLite tables)
# ---------------------------------------------------------------------------

class SongORM(Base):
    """Represents a song in the catalog."""

    __tablename__ = "songs"

    id = Column(String(36), primary_key=True)
    title = Column(String(255), nullable=False)
    artist = Column(String(255), nullable=False)
    genre = Column(String(100), nullable=False)
    popularity = Column(Float, default=0.0)  # 0.0 – 1.0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "artist": self.artist,
            "genre": self.genre,
            "popularity": self.popularity,
        }


class PlaylistORM(Base):
    """Represents a user's playlist."""

    __tablename__ = "playlists"

    id = Column(String(36), primary_key=True)
    name = Column(String(255), nullable=False)
    user_id = Column(String(36), nullable=False, index=True)
    song_ids = Column(Text, default="[]")  # JSON-encoded list of song IDs
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    def get_song_ids(self) -> List[str]:
        return json.loads(self.song_ids) if self.song_ids else []

    def set_song_ids(self, ids: List[str]) -> None:
        self.song_ids = json.dumps(ids)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "user_id": self.user_id,
            "song_ids": self.get_song_ids(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


# ---------------------------------------------------------------------------
# Pydantic Schemas (request / response validation)
# ---------------------------------------------------------------------------

class SongSchema(BaseModel):
    """Public representation of a Song."""
    id: str
    title: str
    artist: str
    genre: str
    popularity: float = 0.0

    model_config = {"from_attributes": True}


class PlaylistCreateRequest(BaseModel):
    """Body for POST /playlists."""
    name: str = Field(..., min_length=1, max_length=255)
    user_id: str = Field(..., min_length=1)


class PlaylistUpdateRequest(BaseModel):
    """Body for PUT /playlists/{id}."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)


class PlaylistSchema(BaseModel):
    """Public representation of a Playlist."""
    id: str
    name: str
    user_id: str
    song_ids: List[str] = []
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    model_config = {"from_attributes": True}
