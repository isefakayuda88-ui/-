from fastapi import FastAPI

from services.api.app.core.admin import AdminRBACMiddleware
from services.api.app.core.config import Settings, get_settings
from services.api.app.core.errors import BusinessError, business_error_handler
from services.api.app.core.health import router as health_router
from services.api.app.core.request_context import TraceIdMiddleware
from services.api.app.modules import register_module_routers


def create_app(settings: Settings | None = None) -> FastAPI:
    active_settings = settings or get_settings()
    app = FastAPI(title=active_settings.app_name)
    app.add_middleware(TraceIdMiddleware)
    app.add_middleware(AdminRBACMiddleware)
    app.add_exception_handler(BusinessError, business_error_handler)
    app.include_router(health_router)
    register_module_routers(app)
    return app


app = create_app()
