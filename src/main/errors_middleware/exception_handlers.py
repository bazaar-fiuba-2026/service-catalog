from fastapi import Request
from fastapi.responses import JSONResponse
from loguru import logger
from src.main.utils.constants import ERROR_MEDIA_TYPE
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exception_mappers import ErrorMapper


async def not_found_handler(request: Request, exc: NotFoundError):
    """Build response for errors."""
    logger.warning(f"Not found error on {request.url.path}: {exc.message}")
    exception = ErrorMapper.map_to_not_found(exc.message, str(request.url.path))
    return JSONResponse(
        status_code=404, content=exception.model_dump(), media_type=ERROR_MEDIA_TYPE
    )


async def bad_request_handler(request: Request, exc: BadRequestException):
    """Build response for errors."""
    logger.warning(f"Bad request error on {request.url.path}: {exc.message}")
    exception = ErrorMapper.map_to_bad_request(exc.message, str(request.url.path))
    return JSONResponse(
        status_code=400, content=exception.model_dump(), media_type=ERROR_MEDIA_TYPE
    )
