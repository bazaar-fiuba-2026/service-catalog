from pydantic import BaseModel


class ToggleSellerEnabledRequest(BaseModel):
    seller_enabled: bool
