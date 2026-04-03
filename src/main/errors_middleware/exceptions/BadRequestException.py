class BadRequestException(Exception):
    """Exception when a request is invalid."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)
