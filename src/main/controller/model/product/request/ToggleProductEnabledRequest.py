from pydantic import BaseModel


class ToggleProductEnabledRequest(BaseModel):
    enabled: bool
