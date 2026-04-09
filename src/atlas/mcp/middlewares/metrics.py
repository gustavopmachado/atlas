import logging
import time

from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools.tool import ToolResult
from mcp import McpError
from mcp.types import INVALID_PARAMS

logger = logging.getLogger("atlas.mcp")


class MetricsMiddleware(Middleware):
    async def on_call_tool(
        self,
        context: MiddlewareContext,
        call_next: CallNext,
    ) -> ToolResult:
        status, result = "success", None

        services = context.fastmcp_context.lifespan_context.get("services")
        metrics = services.metrics

        metrics.tool.on_start(context)
        start = time.perf_counter()

        try:
            result = await call_next(context)
            return result

        except McpError as error:
            if error.error.code == INVALID_PARAMS:
                status = "client error"
            else:
                status = "server error"
            raise

        except Exception:
            status = "server error"
            raise

        finally:
            latency = (time.perf_counter() - start) * 1000
            metrics.tool.on_end(
                context,
                result=result,
                status=status,
                latency=latency,
            )
