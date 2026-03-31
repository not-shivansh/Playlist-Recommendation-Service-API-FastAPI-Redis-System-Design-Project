"""
Abstract base repository — Dependency Inversion Principle.

Concrete repositories implement this interface so the service layer
never depends on storage details.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class Repository(ABC):
    """Generic CRUD contract."""

    @abstractmethod
    def get_by_id(self, entity_id: str) -> Optional[Any]:
        ...

    @abstractmethod
    def get_all(self) -> List[Any]:
        ...

    @abstractmethod
    def create(self, entity: Any) -> Any:
        ...

    @abstractmethod
    def update(self, entity_id: str, data: Dict[str, Any]) -> Optional[Any]:
        ...

    @abstractmethod
    def delete(self, entity_id: str) -> bool:
        ...
