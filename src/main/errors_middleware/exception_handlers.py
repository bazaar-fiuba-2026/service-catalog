from fastapi import Request
from fastapi.responses import JSONResponse
from loguru import logger
from src.main.utils.constants import ERROR_MEDIA_TYPE
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exceptions.ConflictException import ConflictException
from src.main.errors_middleware.exception_mappers import ErrorMapper


async def not_found_handler(request: Request, exc: NotFoundError):
    logger.warning(f"Not found error on {request.url.path}: {exc.message}")
    exception = ErrorMapper.map_to_not_found(exc.message, str(request.url.path))
    return JSONResponse(
        status_code=404, content=exception.model_dump(), media_type=ERROR_MEDIA_TYPE
    )


async def bad_request_handler(request: Request, exc: BadRequestException):
    logger.warning(f"Bad request error on {request.url.path}: {exc.message}")
    exception = ErrorMapper.map_to_bad_request(exc.message, str(request.url.path))
    return JSONResponse(
        status_code=400, content=exception.model_dump(), media_type=ERROR_MEDIA_TYPE
    )


async def conflict_handler(request: Request, exc: ConflictException):
    logger.warning(f"Conflict error on {request.url.path}: {exc.message}")
    exception = ErrorMapper.map_to_conflict(exc.message, str(request.url.path))
    return JSONResponse(
        status_code=409, content=exception.model_dump(), media_type=ERROR_MEDIA_TYPE
    )
