import os

# ---------------------------------------------------------------------------
# Application Configuration
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# SQLite database
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'playlist_service.db')}"

# Redis / fakeredis
USE_FAKE_REDIS = True          # Set False when a real Redis server is available
REDIS_URL = "redis://localhost:6379/0"

# Cache
CACHE_TTL_SECONDS = 600        # 10 minutes

# Rate Limiting (Token Bucket)
RATE_LIMIT_CAPACITY = 100      # max tokens
RATE_LIMIT_REFILL_RATE = 100   # tokens refilled per minute
RATE_LIMIT_WINDOW_SECONDS = 60

# Server
HOST = "0.0.0.0"
PORT = 8000
