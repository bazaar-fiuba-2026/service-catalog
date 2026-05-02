from pydantic import BaseModel
from src.main.service.model.Stock import Stock


class StockResponse(BaseModel):
    product_id: int
    quantity: int

    @staticmethod
    def from_(stock: Stock) -> "StockResponse":
        return StockResponse(product_id=stock.product_id, quantity=stock.quantity)
