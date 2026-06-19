"""FastAPI application entrypoint.

Configures shared logging, then mounts every module router. All three modules —
including notifications — are served from this single app, because the repo
ships as a monolith. The notifications router is mounted here on purpose; it has
not been extracted.
"""

from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import configure_logging
from app.modules.notifications.router import router as notifications_router
from app.modules.orders.router import router as orders_router
from app.modules.users.router import router as users_router

configure_logging()

app = FastAPI(title=settings.SERVICE_NAME)

app.include_router(users_router)
app.include_router(orders_router)
app.include_router(notifications_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.SERVICE_NAME}
