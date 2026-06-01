#!/usr/bin/env python3
import src.main.utils.dd_tracer
import os
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from loguru import logger
from src.main.controller.ProductsController import router as products_router
from src.main.controller.CategoriesController import router as categories_router
from src.main.controller.StockController import router as stock_router
from src.main.controller.HealthcheckController import router as healthcheck_router
from src.main.utils.logger_config import setup_logger
from src.main.repository.db_utils import init_database
from src.main.errors_middleware.exception_handlers import (
    not_found_handler,
    bad_request_handler,
    conflict_handler,
)
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exceptions.ConflictException import ConflictException
from src.main.errors_middleware.exception_mappers import ErrorMapper
from src.main.utils.constants import ERROR_MEDIA_TYPE
from src.main.validations_middleware.RequireJsonContentTypeMiddleware import (
    RequireJsonContentTypeMiddleware,
)
import uvicorn

setup_logger()
app = FastAPI(title="Products API", version="1.0.0")


async def request_validation_handler(request: Request, exc: RequestValidationError):
    exception = ErrorMapper.map_to_bad_request(
        "Invalid request body", str(request.url.path)
    )
    return JSONResponse(
        status_code=400, content=exception.model_dump(), media_type=ERROR_MEDIA_TYPE
    )


app.include_router(stock_router)
app.include_router(products_router)
app.include_router(categories_router)
app.include_router(healthcheck_router)

app.add_exception_handler(NotFoundError, not_found_handler)
app.add_exception_handler(BadRequestException, bad_request_handler)
app.add_exception_handler(ConflictException, conflict_handler)
app.add_exception_handler(RequestValidationError, request_validation_handler)

app.add_middleware(RequireJsonContentTypeMiddleware)

if __name__ == "__main__":
    logger.info("Initializing database")
    init_database()
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8080))
    logger.info(f"Starting API on {host}:{port}")

    environment = os.getenv("ENVIRONMENT", "development")
    logger.info(f"Actual environment: {environment}")

    uvicorn.run(app, host=host, port=port)
