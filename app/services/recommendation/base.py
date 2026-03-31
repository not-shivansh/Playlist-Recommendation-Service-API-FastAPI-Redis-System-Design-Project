"""
Strategy Pattern — abstract base for recommendation algorithms.
"""

from abc import ABC, abstractmethod
from typing import List

from sqlalchemy.orm import Session

from app.models.playlist import SongORM


class RecommendationStrategy(ABC):
    """
    All recommendation strategies implement this interface.
    Open/Closed Principle: new strategies can be added without modifying
    existing code.
    """

    @abstractmethod
    def recommend(self, db: Session, user_id: str, n: int = 10) -> List[SongORM]:
        """Return up to *n* recommended songs for *user_id*."""
        ...
