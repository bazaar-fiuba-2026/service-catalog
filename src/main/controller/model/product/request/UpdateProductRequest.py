from pydantic import BaseModel, Field


class UpdateProductRequest(BaseModel):
    title: str
    description: str
    price: float = Field(..., json_schema_extra={"example": 0.01})
