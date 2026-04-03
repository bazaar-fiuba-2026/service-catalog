from pydantic import BaseModel


# todo el nombre de la clase va en snake y sin mayus?
class ErrorResponse(BaseModel):
    """Error returned by the api."""

    type: str
    title: str
    status: int
    detail: str
    instance: str
