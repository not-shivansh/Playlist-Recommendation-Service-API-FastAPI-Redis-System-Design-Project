"""
Popularity-Based Recommendation Strategy.

The simplest strategy — returns the globally most popular songs.
"""

from __future__ import annotations

from typing import List, Set

from sqlalchemy.orm import Session

from app.models.playlist import PlaylistORM, SongORM
from app.repositories.playlist_repo import PlaylistRepository
from app.repositories.song_repo import SongRepository
from app.services.recommendation.base import RecommendationStrategy


class PopularityBasedStrategy(RecommendationStrategy):
    """Return the top-N most popular songs the user hasn't heard yet."""

    def recommend(self, db: Session, user_id: str, n: int = 10) -> List[SongORM]:
        playlist_repo = PlaylistRepository(db)
        song_repo = SongRepository(db)

        # Gather user's existing songs
        user_playlists: List[PlaylistORM] = playlist_repo.get_by_user_id(user_id)
        user_song_ids: Set[str] = set()
        for pl in user_playlists:
            user_song_ids.update(pl.get_song_ids())

        # Get all songs ordered by popularity
        all_songs = song_repo.get_top_by_popularity(n + len(user_song_ids))

        # Filter out songs the user already has
        recommendations = [s for s in all_songs if s.id not in user_song_ids]

        return recommendations[:n]
