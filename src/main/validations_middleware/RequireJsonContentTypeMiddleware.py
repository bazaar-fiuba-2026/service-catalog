from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from fastapi.responses import JSONResponse
from src.main.errors_middleware.exception_mappers import ErrorMapper
from src.main.utils.constants import ERROR_MEDIA_TYPE


MULTIPART_ROUTES = {"/image"}


class RequireJsonContentTypeMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method in ("POST", "PUT", "PATCH"):
            if any(request.url.path.endswith(suffix) for suffix in MULTIPART_ROUTES):
                return await call_next(request)
            content_type = request.headers.get("content-type", "")
            if not content_type.startswith("application/json"):
                err = ErrorMapper.map_to_bad_request(
                    "Content-Type must be application/json", str(request.url.path)
                )
                return JSONResponse(
                    status_code=400,
                    content=err.model_dump(),
                    media_type=ERROR_MEDIA_TYPE,
                )
        return await call_next(request)
