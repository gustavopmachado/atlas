"""
Simplified FastMCP error handling middleware.

Logging is handled at a lower level for consistent observability.
This middleware only translates internal exceptions into MCP errors.
"""

import asyncio
from typing import Any

from fastmcp.exceptions import NotFoundError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from mcp import McpError
from mcp.types import INTERNAL_ERROR, INVALID_PARAMS, ErrorData

from atlas.exceptions import InvalidParamsError

McpErrorCode = int
ErrorMessagePrefix = str | None

NOT_FOUND = -32001
RESOURCE_NOT_FOUND = -32002
SERVER_ERROR = -32000

ERROR_MAP: dict[
    type[Exception],
    tuple[McpErrorCode, ErrorMessagePrefix],
] = {
    ValueError: (
        INVALID_PARAMS,
        "Invalid params",
    ),
    TypeError: (
        INVALID_PARAMS,
        "Invalid params",
    ),
    InvalidParamsError: (
        INVALID_PARAMS,
        None,
    ),
    FileNotFoundError: (
        NOT_FOUND,
        "Resource not found",
    ),
    KeyError: (
        NOT_FOUND,
        "Resource not found",
    ),
    NotFoundError: (
        NOT_FOUND,
        "Resource not found",
    ),
    PermissionError: (
        SERVER_ERROR,
        "Permission denied",
    ),
    TimeoutError: (
        SERVER_ERROR,
        "Request timeout",
    ),
    asyncio.TimeoutError: (
        SERVER_ERROR,
        "Request timeout",
    ),
}


class ErrorHandlingMiddleware(Middleware):
    @staticmethod
    def _get_root_error(error: Exception) -> Exception:
        return error.__cause__ or error

    @staticmethod
    def _extract_error_context(error: Exception) -> dict[str, Any] | None:
        return getattr(error, "context", None)

    def _resolve_error_spec(
        self,
        root: Exception,
        context: MiddlewareContext,
    ) -> tuple[int, str]:
        for cls in type(root).__mro__:
            spec = ERROR_MAP.get(cls)

            if spec:
                code, prefix = spec

                if code == NOT_FOUND:
                    method = context.method or ""
                    primitive, *_ = method.split("/")

                    if primitive == "resources":
                        code = RESOURCE_NOT_FOUND

                message = str(root) if prefix is None else f"{prefix}: {root}"
                return code, message

        return INTERNAL_ERROR, f"Internal error: {root}"

    def _transform_error(
        self,
        error: Exception,
        context: MiddlewareContext,
    ) -> McpError:
        if isinstance(error, McpError):
            return error

        root = self._get_root_error(error)
        code, message = self._resolve_error_spec(root, context)
        data = self._extract_error_context(root)

        return McpError(ErrorData(code=code, message=message, data=data))

    async def on_message(
        self,
        context: MiddlewareContext,
        call_next: CallNext,
    ) -> Any:
        try:
            return await call_next(context)

        except Exception as error:
            raise self._transform_error(error, context) from error
