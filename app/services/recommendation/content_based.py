"""
Content-Based Recommendation Strategy.

Recommends songs that match the genres and artists the user already listens to.
"""

from __future__ import annotations

import random
from collections import Counter
from typing import List, Set

from sqlalchemy.orm import Session

from app.models.playlist import PlaylistORM, SongORM
from app.repositories.playlist_repo import PlaylistRepository
from app.repositories.song_repo import SongRepository
from app.services.recommendation.base import RecommendationStrategy


class ContentBasedStrategy(RecommendationStrategy):
    """
    1. Collect all songs the user has in their playlists.
    2. Find the most frequent genres and artists.
    3. Return songs from those genres/artists that the user hasn't added yet.
    """

    def recommend(self, db: Session, user_id: str, n: int = 10) -> List[SongORM]:
        playlist_repo = PlaylistRepository(db)
        song_repo = SongRepository(db)

        # Gather user's existing song IDs
        user_playlists: List[PlaylistORM] = playlist_repo.get_by_user_id(user_id)
        user_song_ids: Set[str] = set()
        for pl in user_playlists:
            user_song_ids.update(pl.get_song_ids())

        if not user_song_ids:
            # Cold-start fallback: return popular songs
            return song_repo.get_top_by_popularity(n)

        # Analyze genres and artists
        genre_counter: Counter = Counter()
        artist_counter: Counter = Counter()
        for sid in user_song_ids:
            song = song_repo.get_by_id(sid)
            if song:
                genre_counter[song.genre] += 1
                artist_counter[song.artist] += 1

        top_genres = [g for g, _ in genre_counter.most_common(3)]

        # Fetch candidates from top genres, excluding already-listened songs
        candidates: List[SongORM] = []
        for genre in top_genres:
            for song in song_repo.get_by_genre(genre):
                if song.id not in user_song_ids:
                    candidates.append(song)

        # Sort by popularity, add some randomness
        candidates.sort(key=lambda s: s.popularity, reverse=True)
        if len(candidates) > n:
            # Take top 2n and sample n for variety
            pool = candidates[: n * 2]
            random.shuffle(pool)
            candidates = pool[:n]

        return candidates[:n]
