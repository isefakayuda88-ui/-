import json
from contextvars import ContextVar
from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

trace_id_var: ContextVar[str] = ContextVar("trace_id", default="")


def get_trace_id() -> str:
    return trace_id_var.get() or uuid4().hex


class TraceIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[no-untyped-def]
        trace_id = request.headers.get("x-trace-id") or uuid4().hex
        token = trace_id_var.set(trace_id)
        try:
            response = await call_next(request)
            return await inject_trace_id(response, trace_id)
        finally:
            trace_id_var.reset(token)


async def inject_trace_id(response: Response, trace_id: str) -> Response:
    headers = dict(response.headers)
    headers["x-trace-id"] = trace_id

    content_type = headers.get("content-type", "")
    if "application/json" not in content_type:
        response.headers["x-trace-id"] = trace_id
        return response

    body = b""
    async for chunk in response.body_iterator:  # type: ignore[attr-defined]
        body += chunk

    if not body:
        return Response(status_code=response.status_code, headers=headers)

    payload = json.loads(body)
    if isinstance(payload, dict):
        payload.setdefault("trace_id", trace_id)
    else:
        payload = {"trace_id": trace_id, "data": payload}

    headers.pop("content-length", None)
    return Response(
        content=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        status_code=response.status_code,
        headers=headers,
        media_type="application/json",
    )
