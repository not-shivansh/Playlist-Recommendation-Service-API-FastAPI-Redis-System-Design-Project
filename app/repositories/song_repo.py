"""
Song repository — provides the song catalog.

On first startup the database is seeded with ~50 songs spanning multiple
genres so recommendation algorithms have something to work with.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.playlist import SongORM
from app.repositories.base import Repository


# ---------------------------------------------------------------------------
# Seed data: 50 songs across 5 genres
# ---------------------------------------------------------------------------

SEED_SONGS: List[Dict[str, Any]] = [
    # Pop
    {"id": "s01", "title": "Blinding Lights", "artist": "The Weeknd", "genre": "Pop", "popularity": 0.97},
    {"id": "s02", "title": "Shape of You", "artist": "Ed Sheeran", "genre": "Pop", "popularity": 0.95},
    {"id": "s03", "title": "Levitating", "artist": "Dua Lipa", "genre": "Pop", "popularity": 0.93},
    {"id": "s04", "title": "Stay", "artist": "The Kid LAROI & Justin Bieber", "genre": "Pop", "popularity": 0.91},
    {"id": "s05", "title": "Watermelon Sugar", "artist": "Harry Styles", "genre": "Pop", "popularity": 0.89},
    {"id": "s06", "title": "Bad Guy", "artist": "Billie Eilish", "genre": "Pop", "popularity": 0.88},
    {"id": "s07", "title": "Peaches", "artist": "Justin Bieber", "genre": "Pop", "popularity": 0.86},
    {"id": "s08", "title": "Kiss Me More", "artist": "Doja Cat ft. SZA", "genre": "Pop", "popularity": 0.85},
    {"id": "s09", "title": "drivers license", "artist": "Olivia Rodrigo", "genre": "Pop", "popularity": 0.90},
    {"id": "s10", "title": "As It Was", "artist": "Harry Styles", "genre": "Pop", "popularity": 0.94},
    # Rock
    {"id": "s11", "title": "Bohemian Rhapsody", "artist": "Queen", "genre": "Rock", "popularity": 0.96},
    {"id": "s12", "title": "Stairway to Heaven", "artist": "Led Zeppelin", "genre": "Rock", "popularity": 0.92},
    {"id": "s13", "title": "Hotel California", "artist": "Eagles", "genre": "Rock", "popularity": 0.91},
    {"id": "s14", "title": "Sweet Child O' Mine", "artist": "Guns N' Roses", "genre": "Rock", "popularity": 0.90},
    {"id": "s15", "title": "Smells Like Teen Spirit", "artist": "Nirvana", "genre": "Rock", "popularity": 0.89},
    {"id": "s16", "title": "Back in Black", "artist": "AC/DC", "genre": "Rock", "popularity": 0.87},
    {"id": "s17", "title": "Thunderstruck", "artist": "AC/DC", "genre": "Rock", "popularity": 0.85},
    {"id": "s18", "title": "Comfortably Numb", "artist": "Pink Floyd", "genre": "Rock", "popularity": 0.88},
    {"id": "s19", "title": "Wish You Were Here", "artist": "Pink Floyd", "genre": "Rock", "popularity": 0.86},
    {"id": "s20", "title": "Paranoid", "artist": "Black Sabbath", "genre": "Rock", "popularity": 0.82},
    # Hip-Hop / Rap
    {"id": "s21", "title": "HUMBLE.", "artist": "Kendrick Lamar", "genre": "Hip-Hop", "popularity": 0.93},
    {"id": "s22", "title": "God's Plan", "artist": "Drake", "genre": "Hip-Hop", "popularity": 0.92},
    {"id": "s23", "title": "Sicko Mode", "artist": "Travis Scott", "genre": "Hip-Hop", "popularity": 0.90},
    {"id": "s24", "title": "Rockstar", "artist": "Post Malone ft. 21 Savage", "genre": "Hip-Hop", "popularity": 0.89},
    {"id": "s25", "title": "Old Town Road", "artist": "Lil Nas X", "genre": "Hip-Hop", "popularity": 0.94},
    {"id": "s26", "title": "Hotline Bling", "artist": "Drake", "genre": "Hip-Hop", "popularity": 0.87},
    {"id": "s27", "title": "Lose Yourself", "artist": "Eminem", "genre": "Hip-Hop", "popularity": 0.91},
    {"id": "s28", "title": "Rap God", "artist": "Eminem", "genre": "Hip-Hop", "popularity": 0.85},
    {"id": "s29", "title": "Money Trees", "artist": "Kendrick Lamar", "genre": "Hip-Hop", "popularity": 0.84},
    {"id": "s30", "title": "Industry Baby", "artist": "Lil Nas X & Jack Harlow", "genre": "Hip-Hop", "popularity": 0.88},
    # Electronic / EDM
    {"id": "s31", "title": "Titanium", "artist": "David Guetta ft. Sia", "genre": "Electronic", "popularity": 0.90},
    {"id": "s32", "title": "Lean On", "artist": "Major Lazer & DJ Snake", "genre": "Electronic", "popularity": 0.88},
    {"id": "s33", "title": "Wake Me Up", "artist": "Avicii", "genre": "Electronic", "popularity": 0.92},
    {"id": "s34", "title": "Clarity", "artist": "Zedd ft. Foxes", "genre": "Electronic", "popularity": 0.83},
    {"id": "s35", "title": "Faded", "artist": "Alan Walker", "genre": "Electronic", "popularity": 0.89},
    {"id": "s36", "title": "Don't Let Me Down", "artist": "The Chainsmokers", "genre": "Electronic", "popularity": 0.86},
    {"id": "s37", "title": "Scared to Be Lonely", "artist": "Martin Garrix & Dua Lipa", "genre": "Electronic", "popularity": 0.82},
    {"id": "s38", "title": "Animals", "artist": "Martin Garrix", "genre": "Electronic", "popularity": 0.81},
    {"id": "s39", "title": "Levels", "artist": "Avicii", "genre": "Electronic", "popularity": 0.87},
    {"id": "s40", "title": "Alone", "artist": "Marshmello", "genre": "Electronic", "popularity": 0.80},
    # R&B / Soul
    {"id": "s41", "title": "Blinding Lights (R&B Remix)", "artist": "The Weeknd", "genre": "R&B", "popularity": 0.85},
    {"id": "s42", "title": "Say So", "artist": "Doja Cat", "genre": "R&B", "popularity": 0.87},
    {"id": "s43", "title": "Good Days", "artist": "SZA", "genre": "R&B", "popularity": 0.86},
    {"id": "s44", "title": "Leave The Door Open", "artist": "Silk Sonic", "genre": "R&B", "popularity": 0.88},
    {"id": "s45", "title": "Redbone", "artist": "Childish Gambino", "genre": "R&B", "popularity": 0.84},
    {"id": "s46", "title": "Best Part", "artist": "Daniel Caesar ft. H.E.R.", "genre": "R&B", "popularity": 0.83},
    {"id": "s47", "title": "Earned It", "artist": "The Weeknd", "genre": "R&B", "popularity": 0.82},
    {"id": "s48", "title": "Kill Bill", "artist": "SZA", "genre": "R&B", "popularity": 0.91},
    {"id": "s49", "title": "Snooze", "artist": "SZA", "genre": "R&B", "popularity": 0.89},
    {"id": "s50", "title": "Creepin'", "artist": "Metro Boomin, The Weeknd & 21 Savage", "genre": "R&B", "popularity": 0.90},
]


class SongRepository(Repository):
    """Read-heavy repository for the pre-seeded song catalog."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, entity_id: str) -> Optional[SongORM]:
        return self._db.query(SongORM).filter(SongORM.id == entity_id).first()

    def get_all(self) -> List[SongORM]:
        return self._db.query(SongORM).all()

    def get_by_genre(self, genre: str) -> List[SongORM]:
        return self._db.query(SongORM).filter(SongORM.genre == genre).all()

    def get_by_artist(self, artist: str) -> List[SongORM]:
        return self._db.query(SongORM).filter(SongORM.artist == artist).all()

    def get_top_by_popularity(self, n: int = 10) -> List[SongORM]:
        return (
            self._db.query(SongORM)
            .order_by(SongORM.popularity.desc())
            .limit(n)
            .all()
        )

    # -- Write (used only during seeding) ------------------------------------

    def create(self, entity: Any) -> SongORM:
        song = SongORM(**entity)
        self._db.add(song)
        self._db.commit()
        self._db.refresh(song)
        return song

    def update(self, entity_id: str, data: Dict[str, Any]) -> Optional[SongORM]:
        raise NotImplementedError("Song catalog is read-only at runtime")

    def delete(self, entity_id: str) -> bool:
        raise NotImplementedError("Song catalog is read-only at runtime")


def seed_songs(db: Session) -> None:
    """Insert seed songs if the table is empty."""
    count = db.query(SongORM).count()
    if count > 0:
        return
    for s in SEED_SONGS:
        db.add(SongORM(**s))
    db.commit()
