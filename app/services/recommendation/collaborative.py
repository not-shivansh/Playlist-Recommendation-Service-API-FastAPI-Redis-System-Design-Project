"""
Collaborative Filtering Recommendation Strategy.

Recommends songs liked by *other* users who share similar taste.
"""

from __future__ import annotations

import random
from collections import Counter
from typing import Dict, List, Set

from sqlalchemy.orm import Session

from app.models.playlist import PlaylistORM, SongORM
from app.repositories.playlist_repo import PlaylistRepository
from app.repositories.song_repo import SongRepository
from app.services.recommendation.base import RecommendationStrategy


class CollaborativeFilteringStrategy(RecommendationStrategy):
    """
    Simplified user-based collaborative filtering:

    1. Find users whose playlists overlap significantly with the target user.
    2. Recommend songs those similar users have that the target user doesn't.
    """

    def recommend(self, db: Session, user_id: str, n: int = 10) -> List[SongORM]:
        playlist_repo = PlaylistRepository(db)
        song_repo = SongRepository(db)

        # Build the target user's song set
        user_playlists = playlist_repo.get_by_user_id(user_id)
        user_song_ids: Set[str] = set()
        for pl in user_playlists:
            user_song_ids.update(pl.get_song_ids())

        if not user_song_ids:
            return song_repo.get_top_by_popularity(n)

        # Build song sets for every other user
        all_playlists = playlist_repo.get_all()
        other_users: Dict[str, Set[str]] = {}
        for pl in all_playlists:
            if pl.user_id == user_id:
                continue
            other_users.setdefault(pl.user_id, set()).update(pl.get_song_ids())

        # Score other users by Jaccard-like overlap
        scored: List[tuple] = []
        for uid, songs in other_users.items():
            overlap = len(user_song_ids & songs)
            if overlap > 0:
                scored.append((uid, overlap, songs))

        scored.sort(key=lambda x: x[1], reverse=True)

        # Collect candidate songs from similar users
        candidate_counter: Counter = Counter()
        for uid, overlap, songs in scored[:10]:  # top-10 similar users
            for sid in songs - user_song_ids:
                candidate_counter[sid] += overlap  # weight by similarity

        top_ids = [sid for sid, _ in candidate_counter.most_common(n)]

        candidates = [song_repo.get_by_id(sid) for sid in top_ids]
        candidates = [s for s in candidates if s is not None]

        # If not enough data, pad with popular songs
        if len(candidates) < n:
            popular = song_repo.get_top_by_popularity(n)
            seen = {c.id for c in candidates}
            for s in popular:
                if s.id not in seen and s.id not in user_song_ids:
                    candidates.append(s)
                    if len(candidates) >= n:
                        break

        return candidates[:n]
