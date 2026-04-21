from pydantic import BaseModel
from src.main.controller.model.stock.response.StockResponse import StockResponse


class StockDataResponse(BaseModel):
    data: StockResponse
