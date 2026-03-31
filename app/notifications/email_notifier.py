"""
Email Notification Observer.

In a real system this would send emails via SMTP / SendGrid / etc.
Here it logs to the console for demonstration.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

from app.notifications.observer import EventType, Observer

logger = logging.getLogger("notifications.email")


class EmailNotifier(Observer):
    """Simulated email notification channel."""

    def update(self, event_type: EventType, data: Dict[str, Any]) -> None:
        match event_type:
            case EventType.PLAYLIST_CREATED:
                logger.info(
                    "📧 EMAIL → Playlist '%s' created for user %s",
                    data.get("name"),
                    data.get("user_id"),
                )
            case EventType.SONG_ADDED:
                logger.info(
                    "📧 EMAIL → Song '%s' added to playlist '%s'",
                    data.get("song_id"),
                    data.get("playlist_id"),
                )
            case EventType.PLAYLIST_UPDATED:
                logger.info(
                    "📧 EMAIL → Playlist '%s' was updated",
                    data.get("name"),
                )
