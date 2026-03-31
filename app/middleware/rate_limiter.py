"""
Token-Bucket Rate Limiter — FastAPI middleware.

Each user (identified by X-User-Id header or IP) gets a bucket of
100 tokens that refills at 100 tokens / minute.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import JSONResponse

from app.config import RATE_LIMIT_CAPACITY, RATE_LIMIT_REFILL_RATE, RATE_LIMIT_WINDOW_SECONDS


@dataclass
class TokenBucket:
    """A single user's token bucket."""
    capacity: int
    tokens: float = field(init=False)
    refill_rate: float = field(init=False)       # tokens per second
    last_refill: float = field(init=False)

    def __post_init__(self) -> None:
        self.tokens = float(self.capacity)
        self.refill_rate = self.capacity / RATE_LIMIT_WINDOW_SECONDS
        self.last_refill = time.time()

    def _refill(self) -> None:
        now = time.time()
        elapsed = now - self.last_refill
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
        self.last_refill = now

    def consume(self) -> bool:
        """Try to consume one token. Returns True if allowed."""
        self._refill()
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False

    @property
    def remaining(self) -> int:
        self._refill()
        return int(self.tokens)


class RateLimiterMiddleware(BaseHTTPMiddleware):
    """Starlette middleware that enforces per-user rate limits."""

    def __init__(self, app, **kwargs) -> None:
        super().__init__(app, **kwargs)
        self._buckets: Dict[str, TokenBucket] = {}

    def _get_bucket(self, user_key: str) -> TokenBucket:
        if user_key not in self._buckets:
            self._buckets[user_key] = TokenBucket(capacity=RATE_LIMIT_CAPACITY)
        return self._buckets[user_key]

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        # Skip rate-limiting for docs
        if request.url.path in ("/docs", "/redoc", "/openapi.json"):
            return await call_next(request)

        # Identify user by header or IP
        user_key = request.headers.get("X-User-Id") or (
            request.client.host if request.client else "unknown"
        )

        bucket = self._get_bucket(user_key)

        if not bucket.consume():
            return JSONResponse(
                status_code=429,
                content={
                    "success": False,
                    "message": "Rate limit exceeded. Try again later.",
                    "data": None,
                },
                headers={
                    "X-RateLimit-Limit": str(RATE_LIMIT_CAPACITY),
                    "X-RateLimit-Remaining": "0",
                    "Retry-After": str(RATE_LIMIT_WINDOW_SECONDS),
                },
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(RATE_LIMIT_CAPACITY)
        response.headers["X-RateLimit-Remaining"] = str(bucket.remaining)
        return response
