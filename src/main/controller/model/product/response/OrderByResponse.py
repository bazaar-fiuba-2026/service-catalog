from pydantic import BaseModel


class OrderByResponse(BaseModel):
    field: str
    direction: str  # "ASC" o "DESC"

