class CustomExceptionA(Exception):
    status_code = 409
    default_message = "Business rule A was violated"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class CustomExceptionB(Exception):
    status_code = 404
    default_message = "Requested resource was not found"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)
