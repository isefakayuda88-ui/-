from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from redis import Redis
from sqlalchemy import text

from services.api.app.core.config import Settings, get_settings
from services.api.app.core.database import create_database_engine

router = APIRouter(tags=["health"])


def check_database(settings: Settings) -> dict[str, Any]:
    try:
        engine = create_database_engine(settings.database_url)
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception as exc:  # pragma: no cover - exact driver errors vary.
        return {"status": "unavailable", "error": exc.__class__.__name__}


def check_redis(settings: Settings) -> dict[str, Any]:
    try:
        client = Redis.from_url(settings.redis_url, socket_connect_timeout=0.2, socket_timeout=0.2)
        client.ping()
        return {"status": "ok"}
    except Exception as exc:  # pragma: no cover - depends on local services.
        return {"status": "unavailable", "error": exc.__class__.__name__}


def build_health_payload(settings: Settings | None = None) -> dict[str, Any]:
    active_settings = settings or get_settings()
    dependencies = {
        "database": check_database(active_settings),
        "redis": check_redis(active_settings),
    }
    is_ok = all(item["status"] == "ok" for item in dependencies.values())
    return {
        "status": "ok" if is_ok else "degraded",
        "dependencies": dependencies,
    }


@router.get("/healthz")
def healthz() -> JSONResponse:
    settings = get_settings()
    payload = build_health_payload(settings)
    status_code = 200 if payload["status"] == "ok" or not settings.strict_healthcheck else 503
    return JSONResponse(payload, status_code=status_code)
