"""
Observer Pattern — Event system for playlist notifications.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from enum import Enum
from typing import Any, Dict, List

logger = logging.getLogger("notifications")


class EventType(Enum):
    """Events that the system can emit."""
    PLAYLIST_CREATED = "playlist_created"
    SONG_ADDED = "song_added"
    PLAYLIST_UPDATED = "playlist_updated"


class Observer(ABC):
    """Abstract observer — implemented by notification channels."""

    @abstractmethod
    def update(self, event_type: EventType, data: Dict[str, Any]) -> None:
        """Called when an event the observer is subscribed to fires."""
        ...


class EventManager:
    """
    Subject / Publisher in the Observer pattern.

    Manages subscriptions and dispatches events to all registered observers.
    """

    def __init__(self) -> None:
        self._listeners: Dict[EventType, List[Observer]] = {
            et: [] for et in EventType
        }

    def subscribe(self, event_type: EventType, observer: Observer) -> None:
        if observer not in self._listeners[event_type]:
            self._listeners[event_type].append(observer)
            logger.info(
                "Observer %s subscribed to %s",
                observer.__class__.__name__,
                event_type.value,
            )

    def unsubscribe(self, event_type: EventType, observer: Observer) -> None:
        self._listeners[event_type].remove(observer)

    def notify(self, event_type: EventType, data: Dict[str, Any]) -> None:
        """Notify all observers subscribed to this event type."""
        for observer in self._listeners[event_type]:
            try:
                observer.update(event_type, data)
            except Exception as exc:
                logger.error(
                    "Observer %s failed on %s: %s",
                    observer.__class__.__name__,
                    event_type.value,
                    exc,
                )
