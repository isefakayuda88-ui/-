from fastapi import FastAPI

from services.api.app.modules.admin.router import router as admin_router
from services.api.app.modules.auth.router import router as auth_router
from services.api.app.modules.config.router import router as config_router
from services.api.app.modules.event.router import router as event_router
from services.api.app.modules.leaderboard.router import router as leaderboard_router
from services.api.app.modules.level.router import router as level_router
from services.api.app.modules.prop_ad.router import router as prop_ad_router
from services.api.app.modules.replay.router import router as replay_router
from services.api.app.modules.risk.router import router as risk_router
from services.api.app.modules.session.router import router as session_router

MODULE_ROUTERS = (
    auth_router,
    config_router,
    level_router,
    session_router,
    replay_router,
    prop_ad_router,
    leaderboard_router,
    risk_router,
    event_router,
    admin_router,
)


def register_module_routers(app: FastAPI) -> None:
    for router in MODULE_ROUTERS:
        app.include_router(router)
