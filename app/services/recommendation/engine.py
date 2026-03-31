"""
Recommendation Engine — the Strategy-pattern *context*.

Holds a strategy and delegates the `recommend()` call.
Strategies can be swapped at runtime via the API's `?strategy=` parameter.
"""

from __future__ import annotations

from typing import Dict, List, Type

from sqlalchemy.orm import Session

from app.models.playlist import SongORM
from app.services.recommendation.base import RecommendationStrategy
from app.services.recommendation.collaborative import CollaborativeFilteringStrategy
from app.services.recommendation.content_based import ContentBasedStrategy
from app.services.recommendation.popularity import PopularityBasedStrategy

# Registry of available strategies
STRATEGY_MAP: Dict[str, Type[RecommendationStrategy]] = {
    "content_based": ContentBasedStrategy,
    "collaborative": CollaborativeFilteringStrategy,
    "popularity": PopularityBasedStrategy,
}

DEFAULT_STRATEGY = "popularity"


class RecommendationEngine:
    """
    Context that delegates to a pluggable RecommendationStrategy.

    Usage:
        engine = RecommendationEngine(strategy_name="content_based")
        songs = engine.get_recommendations(db, user_id="u1", n=10)
    """

    def __init__(self, strategy_name: str | None = None) -> None:
        name = strategy_name or DEFAULT_STRATEGY
        if name not in STRATEGY_MAP:
            raise ValueError(
                f"Unknown strategy '{name}'. "
                f"Available: {list(STRATEGY_MAP.keys())}"
            )
        self._strategy: RecommendationStrategy = STRATEGY_MAP[name]()
        self._strategy_name = name

    @property
    def strategy_name(self) -> str:
        return self._strategy_name

    def get_recommendations(
        self, db: Session, user_id: str, n: int = 10
    ) -> List[SongORM]:
        return self._strategy.recommend(db, user_id, n)
