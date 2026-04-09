from pathlib import Path

from fastmcp import FastMCP
from fastmcp.server.providers import FileSystemProvider

from atlas.mcp.lifespan import lifespan
from atlas.mcp.middlewares import ErrorHandlingMiddleware, MetricsMiddleware
from atlas.metadata import SERVICE_NAME
from atlas.telemetry.logging import setup_logging
from atlas.version import __version__

setup_logging()

server = FastMCP(
    name=SERVICE_NAME,
    version=__version__,
    lifespan=lifespan,
    middleware=[
        MetricsMiddleware(),
        ErrorHandlingMiddleware(),
    ],
    providers=[
        FileSystemProvider(root=Path(__file__).parent / "tools"),
    ],
)

if __name__ == "__main__":
    server.run()
