"""
Tests for Playlist CRUD APIs.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

HEADERS = {"X-User-Id": "test-user-1"}


class TestPlaylistCRUD:
    """Test full lifecycle: create → read → update → delete."""

    created_id: str = ""

    def test_01_create_playlist(self):
        resp = client.post(
            "/playlists",
            json={"name": "My Rock Playlist", "user_id": "test-user-1"},
            headers=HEADERS,
        )
        assert resp.status_code == 201
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["name"] == "My Rock Playlist"
        TestPlaylistCRUD.created_id = body["data"]["id"]

    def test_02_get_playlist(self):
        resp = client.get(f"/playlists/{self.created_id}", headers=HEADERS)
        assert resp.status_code == 200
        assert resp.json()["data"]["id"] == self.created_id

    def test_03_update_playlist(self):
        resp = client.put(
            f"/playlists/{self.created_id}",
            json={"name": "My Updated Rock Playlist"},
            headers=HEADERS,
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["name"] == "My Updated Rock Playlist"

    def test_04_add_song(self):
        resp = client.post(
            f"/playlists/{self.created_id}/songs/s11",
            headers=HEADERS,
        )
        assert resp.status_code == 200
        assert "s11" in resp.json()["data"]["song_ids"]

    def test_05_add_another_song(self):
        resp = client.post(
            f"/playlists/{self.created_id}/songs/s12",
            headers=HEADERS,
        )
        assert resp.status_code == 200
        song_ids = resp.json()["data"]["song_ids"]
        assert "s11" in song_ids
        assert "s12" in song_ids

    def test_06_remove_song(self):
        resp = client.delete(
            f"/playlists/{self.created_id}/songs/s12",
            headers=HEADERS,
        )
        assert resp.status_code == 200
        assert "s12" not in resp.json()["data"]["song_ids"]

    def test_07_list_playlists(self):
        resp = client.get("/playlists", headers=HEADERS)
        assert resp.status_code == 200
        assert isinstance(resp.json()["data"], list)

    def test_08_delete_playlist(self):
        resp = client.delete(f"/playlists/{self.created_id}", headers=HEADERS)
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_09_get_deleted_returns_404(self):
        resp = client.get(f"/playlists/{self.created_id}", headers=HEADERS)
        assert resp.status_code == 404


class TestPlaylistValidation:
    """Edge cases and validation."""

    def test_create_missing_name(self):
        resp = client.post(
            "/playlists",
            json={"user_id": "u1"},
            headers=HEADERS,
        )
        assert resp.status_code == 422  # Pydantic validation error

    def test_get_nonexistent(self):
        resp = client.get("/playlists/does-not-exist", headers=HEADERS)
        assert resp.status_code == 404
