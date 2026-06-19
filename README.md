# Mock Monolith

A small Python monolith used as the demo codebase for the guide *Generating
Architecture-Aware Code with Catio MCP*. It exposes three modules — **users**,
**orders**, and **notifications** — behind a single FastAPI app. The point of
the repo is to be internally consistent enough that an AI assistant can read its
patterns and generate new, matching code.

> **Note:** `notifications` is currently coupled inside the monolith on purpose.
> It is the extraction target for the guide; this repo is the "before" state and
> does not pre-split it.

## Stack

- **Python 3.11**
- **FastAPI** — HTTP layer
- **SQLAlchemy** + **Postgres** — models and persistence
- **Redis** (`redis-py`) — cache (orders' user lookup) and a notification dedup key
- **Docker / docker-compose** — app + Postgres + Redis
- **pytest** — test convention

## Conventions

These shared patterns are the whole reason the repo exists. Any extracted
service should reuse them rather than inventing new ones:

- **Shared DB session factory** — `app/core/db.py` (`engine`, `SessionLocal`,
  `get_session`, `Base`). No module builds its own engine.
- **Shared Redis client** — `app/core/cache.py` (`redis_client`).
- **Centralized settings** — `app/core/config.py` (`settings`), all from env vars
  (`DATABASE_URL`, `REDIS_URL`, `SERVICE_NAME`, `LOG_LEVEL`).
- **Centralized logging** — `app/core/logging.py` (`configure_logging`), called
  once in `main.py`.
- **Consistent layering per module** — `router.py` → `service.py` →
  `repository.py`, with `models.py` for SQLAlchemy models. Routers hold no
  business logic; repositories take an injected session and never make one.

## Modules

| Module | Responsibility | Infra used |
| --- | --- | --- |
| `users` | CRUD over `User` | Postgres (shared session) |
| `orders` | CRUD over `Order` (tied to `user_id`); cached user lookup | Postgres + Redis cache |
| `notifications` | Sends/records a notification when an order is created | Postgres + Redis dedup (`notif:sent:{order_id}`) |

`notifications` reads order and user data via **direct imports** of the orders
and users repositories. That coupling is intentional and visible — it is exactly
what the guide's extraction step decouples.

## Project layout

```
app/
  main.py            # FastAPI app, mounts users/orders/notifications routers
  core/              # shared db, cache, config, logging
  modules/
    users/           # router -> service -> repository -> models
    orders/
    notifications/   # extraction target, still inside the monolith
tests/               # trivial pytest tests (in-memory SQLite, no live DB)
```

## Running locally

A live database is **not** required for the guide's demo, but the stack runs:

```bash
docker-compose up --build
```

This starts the app on `http://localhost:8000` (interactive docs at `/docs`),
plus Postgres and Redis. Health check:

```bash
curl http://localhost:8000/health
```

## Tests

```bash
pip install -r requirements.txt
pytest
```

The tests use in-memory SQLite and do not need Postgres or Redis running.
