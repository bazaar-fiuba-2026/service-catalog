from fastapi import APIRouter, Depends
from src.main.controller.model.stock.request.StockAdjustRequest import (
    StockAdjustRequest,
)
from src.main.controller.model.stock.response.StockResponse import StockResponse
from src.main.controller.model.stock.response.StockDataResponse import StockDataResponse
from src.main.service.StockService import StockService

router = APIRouter(prefix="/products", tags=["stock"])


def get_stock_service() -> StockService:
    return StockService()


@router.get("/{id}/stock", response_model=StockDataResponse, status_code=200)
def get_stock(id: int, service: StockService = Depends(get_stock_service)):
    stock = service.get_stock(id)
    return StockDataResponse(data=StockResponse.from_(stock))


@router.patch("/{id}/stock", response_model=StockDataResponse, status_code=200)
def adjust_stock(
    id: int,
    request: StockAdjustRequest,
    service: StockService = Depends(get_stock_service),
):
    stock = service.adjust_stock(id, request.operation, request.amount)
    return StockDataResponse(data=StockResponse.from_(stock))


@router.delete("/{id}/stock", response_model=None, status_code=204)
def delete_stock(id: int, service: StockService = Depends(get_stock_service)):
    service.delete_stock(id)
