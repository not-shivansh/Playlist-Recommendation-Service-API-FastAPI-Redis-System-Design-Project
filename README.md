# 🎵 Playlist & Recommendation Service API

> A mini Spotify backend built with **FastAPI** — featuring playlist management, personalized song recommendations, Redis caching, and rate limiting.

## ✨ Features

| Feature | Details |
|---------|---------|
| 🎵 **Playlist CRUD** | Create, read, update, delete playlists; add/remove songs |
| 🤖 **Recommendation Engine** | 3 strategies: content-based, collaborative filtering, popularity |
| ⚡ **Caching (Redis)** | Cache-aside pattern with 10-minute TTL |
| 🚦 **Rate Limiting** | Token Bucket — 100 requests/minute per user |
| 🔔 **Notifications** | Observer pattern — email & push notifications (simulated) |

## 🏗️ Architecture

```
Client
  ↓
FastAPI (Routes)     ← Rate Limiter Middleware
  ↓
Service Layer        ← Observer Notifications
  ↓
Cache (Redis)        ← Cache-Aside Pattern
  ↓
Database (SQLite)    ← Repository Pattern
```

## 🧩 Design Patterns

- **Strategy Pattern** — Switch recommendation algorithms at runtime
- **Observer Pattern** — Notify multiple channels on playlist events
- **Repository Pattern** — Abstract data access behind interfaces
- **Cache-Aside** — Lazy-load cache, invalidate on writes
- **SOLID Principles** — Clean, maintainable, extensible code

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the server

```bash
uvicorn app.main:app --reload --port 8000
```

### 3. Open Swagger UI

Visit: [http://localhost:8000/docs](http://localhost:8000/docs)

## 📝 API Endpoints

### Playlists

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/playlists` | Create a playlist |
| GET | `/playlists` | List all playlists |
| GET | `/playlists/{id}` | Get playlist by ID |
| PUT | `/playlists/{id}` | Update playlist name |
| DELETE | `/playlists/{id}` | Delete playlist |
| POST | `/playlists/{id}/songs/{songId}` | Add song to playlist |
| DELETE | `/playlists/{id}/songs/{songId}` | Remove song from playlist |

### Recommendations

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/recommendations?user_id=...&strategy=...&n=10` | Get recommendations |
| GET | `/recommendations/personalized?user_id=...` | Personalized (content-based) |

### Songs

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/songs` | Browse song catalog |
| GET | `/songs?genre=Rock` | Filter by genre |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Welcome / info |
| GET | `/health` | Health check |

## 🧪 Running Tests

```bash
pytest tests/ -v
```

## 📊 Performance

| Metric | Without Cache | With Cache |
|--------|--------------|------------|
| Response Time | ~50ms | ~5ms |
| DB Load | High | Low |
| Scalability | Medium | High |

## 📁 Project Structure

```
app/
├── main.py                     # FastAPI entry point
├── config.py                   # Configuration
├── database.py                 # SQLAlchemy engine & session
├── models/                     # Pydantic schemas + ORM models
├── repositories/               # Data access layer
├── services/                   # Business logic
│   └── recommendation/         # Strategy pattern implementations
├── cache/                      # Redis cache-aside
├── middleware/                 # Rate limiter
├── notifications/              # Observer pattern
└── routes/                     # API endpoints
```

## 🛠️ Tech Stack

- **Python 3.10+**
- **FastAPI** — Modern async web framework
- **SQLAlchemy** — ORM for SQLite
- **Pydantic v2** — Data validation
- **fakeredis** — In-process Redis for zero-setup caching
- **Uvicorn** — ASGI server

## 📈 Future Enhancements

- OAuth authentication
- WebSocket real-time notifications
- AI-based recommendations
- Docker containerization
- Deployment on AWS/GCP
