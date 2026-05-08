from pydantic import BaseModel


class ToggleProductAdminEnabledRequest(BaseModel):
    admin_enabled: bool
