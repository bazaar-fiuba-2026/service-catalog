from pydantic import BaseModel

from src.main.controller.model.product.response.ProductAuditLogResponse import (
    ProductAuditLogResponse,
)


class ProductHistoryDataResponse(BaseModel):
    data: list[ProductAuditLogResponse]
