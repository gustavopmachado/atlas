from typing import Any


class BaseError(Exception):
    def __init__(self, message: str, **context: Any):
        super().__init__(message)
        self.context = context


class InvalidParamsError(BaseError): ...
