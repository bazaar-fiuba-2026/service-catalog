class NotFoundError(Exception):
    """Exception raised whennot found."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)
