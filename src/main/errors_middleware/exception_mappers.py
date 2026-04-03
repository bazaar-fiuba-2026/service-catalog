from src.main.utils.constants import (
    ERROR_BAD_REQUEST,
    ERROR_NOT_FOUND,
    ERROR_TYPE,
)
from src.main.errors_middleware.model.ErrorResponse import ErrorResponse


class ErrorMapper:
    """Map exceptions"""

    @staticmethod
    def map_to_bad_request(detail: str, instance: str) -> ErrorResponse:
        return ErrorResponse(
            type=ERROR_TYPE,
            title=ERROR_BAD_REQUEST,
            status=400,
            detail=detail,
            instance=instance,
        )

    @staticmethod
    def map_to_not_found(detail: str, instance: str) -> ErrorResponse:
        return ErrorResponse(
            type=ERROR_TYPE,
            title=ERROR_NOT_FOUND,
            status=404,
            detail=detail,
            instance=instance,
        )
