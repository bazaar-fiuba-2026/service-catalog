class ConflictException(Exception):
    """Exception when a resource already exists or cannot be modified due to a conflict."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)
