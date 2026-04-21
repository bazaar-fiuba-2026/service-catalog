from pydantic import BaseModel
from src.main.service.model.Stock import Stock


class StockResponse(BaseModel):
    productId: int
    quantity: int

    @staticmethod
    def from_(stock: Stock) -> "StockResponse":
        return StockResponse(productId=stock.product_id, quantity=stock.quantity)
