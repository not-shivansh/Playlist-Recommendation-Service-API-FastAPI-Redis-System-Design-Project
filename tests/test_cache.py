"""
Tests for Cache-Aside behavior.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

HEADERS = {"X-User-Id": "cache-user"}


class TestCacheAside:
    """Verify cache-aside pattern works correctly."""

    def test_cache_miss_then_hit(self):
        # Create a playlist
        resp = client.post(
            "/playlists",
            json={"name": "Cache Test Playlist", "user_id": "cache-user"},
            headers=HEADERS,
        )
        pid = resp.json()["data"]["id"]

        # First GET — cache miss (loads from DB, populates cache)
        r1 = client.get(f"/playlists/{pid}", headers=HEADERS)
        assert r1.status_code == 200

        # Second GET — cache hit (served from cache)
        r2 = client.get(f"/playlists/{pid}", headers=HEADERS)
        assert r2.status_code == 200
        assert r2.json()["data"]["id"] == pid

    def test_cache_invalidation_on_update(self):
        # Create
        resp = client.post(
            "/playlists",
            json={"name": "Invalidation Test", "user_id": "cache-user"},
            headers=HEADERS,
        )
        pid = resp.json()["data"]["id"]

        # Populate cache
        client.get(f"/playlists/{pid}", headers=HEADERS)

        # Update — should invalidate & refresh cache
        client.put(
            f"/playlists/{pid}",
            json={"name": "Updated Name"},
            headers=HEADERS,
        )

        # Get should return updated data
        r = client.get(f"/playlists/{pid}", headers=HEADERS)
        assert r.json()["data"]["name"] == "Updated Name"

    def test_cache_invalidation_on_delete(self):
        # Create
        resp = client.post(
            "/playlists",
            json={"name": "Delete Cache Test", "user_id": "cache-user"},
            headers=HEADERS,
        )
        pid = resp.json()["data"]["id"]

        # Populate cache
        client.get(f"/playlists/{pid}", headers=HEADERS)

        # Delete — should invalidate cache
        client.delete(f"/playlists/{pid}", headers=HEADERS)

        # Get should return 404
        r = client.get(f"/playlists/{pid}", headers=HEADERS)
        assert r.status_code == 404

    def test_recommendation_caching(self):
        """Recommendations should be cached after first request."""
        r1 = client.get(
            "/recommendations?user_id=cache-user&strategy=popularity&n=3",
            headers=HEADERS,
        )
        assert r1.status_code == 200

        r2 = client.get(
            "/recommendations?user_id=cache-user&strategy=popularity&n=3",
            headers=HEADERS,
        )
        assert r2.status_code == 200
        assert "cache" in r2.json()["message"].lower()
