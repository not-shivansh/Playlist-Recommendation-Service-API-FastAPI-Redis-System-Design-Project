"""
Push Notification Observer.

Simulates push notifications (e.g. Firebase Cloud Messaging) by logging.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

from app.notifications.observer import EventType, Observer

logger = logging.getLogger("notifications.push")


class PushNotifier(Observer):
    """Simulated push notification channel."""

    def update(self, event_type: EventType, data: Dict[str, Any]) -> None:
        match event_type:
            case EventType.PLAYLIST_CREATED:
                logger.info(
                    "🔔 PUSH → New playlist '%s' created!",
                    data.get("name"),
                )
            case EventType.SONG_ADDED:
                logger.info(
                    "🔔 PUSH → Song added to playlist '%s'",
                    data.get("playlist_id"),
                )
            case EventType.PLAYLIST_UPDATED:
                logger.info(
                    "🔔 PUSH → Playlist '%s' updated",
                    data.get("name"),
                )
