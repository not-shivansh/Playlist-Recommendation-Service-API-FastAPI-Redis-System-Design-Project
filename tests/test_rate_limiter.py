"""
Tests for the Token-Bucket Rate Limiter.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestRateLimiter:
    """Verify rate-limit headers and 429 behavior."""

    def test_rate_limit_headers_present(self):
        resp = client.get("/health", headers={"X-User-Id": "rl-user"})
        assert resp.status_code == 200
        assert "X-RateLimit-Limit" in resp.headers
        assert "X-RateLimit-Remaining" in resp.headers
        assert resp.headers["X-RateLimit-Limit"] == "100"

    def test_rate_limit_decrements(self):
        # Use a unique user to avoid cross-test pollution
        user = "rl-decrement-user"
        r1 = client.get("/health", headers={"X-User-Id": user})
        remaining_1 = int(r1.headers["X-RateLimit-Remaining"])

        r2 = client.get("/health", headers={"X-User-Id": user})
        remaining_2 = int(r2.headers["X-RateLimit-Remaining"])

        assert remaining_2 < remaining_1

    def test_rate_limit_exceeded(self):
        """Spam requests until we hit 429."""
        user = "rl-spam-user"
        last_status = 200
        for i in range(110):
            resp = client.get("/health", headers={"X-User-Id": user})
            last_status = resp.status_code
            if last_status == 429:
                break

        assert last_status == 429
