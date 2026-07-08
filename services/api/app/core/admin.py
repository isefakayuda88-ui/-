from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class AdminRBACMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[no-untyped-def]
        if not request.url.path.startswith("/api/v1/admin"):
            return await call_next(request)

        admin_user = request.headers.get("x-admin-user") or "local_admin"
        request.state.admin_user = admin_user
        response = await call_next(request)
        response.headers["x-admin-user"] = admin_user
        return response
