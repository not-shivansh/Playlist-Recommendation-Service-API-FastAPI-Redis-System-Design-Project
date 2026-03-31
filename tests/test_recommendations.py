"""
Tests for the Recommendation API.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

HEADERS = {"X-User-Id": "rec-user-1"}


class TestSongCatalog:
    """Test the /songs endpoint."""

    def test_list_all_songs(self):
        resp = client.get("/songs", headers=HEADERS)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert len(data) >= 50  # seeded catalog

    def test_filter_by_genre(self):
        resp = client.get("/songs?genre=Rock", headers=HEADERS)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert all(s["genre"] == "Rock" for s in data)


class TestRecommendations:
    """Test recommendation strategies."""

    def test_popularity_strategy(self):
        resp = client.get(
            "/recommendations?user_id=rec-user-1&strategy=popularity&n=5",
            headers=HEADERS,
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert len(data) == 5

    def test_content_based_strategy(self):
        # First create a playlist with some songs
        client.post(
            "/playlists",
            json={"name": "Test CB Playlist", "user_id": "rec-user-1"},
            headers=HEADERS,
        )
        r = client.get("/playlists?user_id=rec-user-1", headers=HEADERS)
        pid = r.json()["data"][0]["id"]

        # Add some Rock songs
        client.post(f"/playlists/{pid}/songs/s11", headers=HEADERS)
        client.post(f"/playlists/{pid}/songs/s12", headers=HEADERS)

        resp = client.get(
            "/recommendations?user_id=rec-user-1&strategy=content_based&n=5",
            headers=HEADERS,
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert len(data) <= 5

    def test_collaborative_strategy(self):
        resp = client.get(
            "/recommendations?user_id=rec-user-1&strategy=collaborative&n=5",
            headers=HEADERS,
        )
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_personalized_endpoint(self):
        resp = client.get(
            "/recommendations/personalized?user_id=rec-user-1&n=5",
            headers=HEADERS,
        )
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_invalid_strategy(self):
        resp = client.get(
            "/recommendations?user_id=rec-user-1&strategy=invalid",
            headers=HEADERS,
        )
        assert resp.status_code == 400  # Invalid strategy name
