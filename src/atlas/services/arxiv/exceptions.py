from atlas.exceptions import BaseError


class ArxivError(BaseError): ...


class ArxivAPIError(ArxivError): ...


class ArxivParsingError(ArxivError): ...
