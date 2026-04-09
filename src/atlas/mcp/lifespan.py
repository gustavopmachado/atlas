import logging
from collections.abc import AsyncIterator
from typing import TypedDict

from fastmcp import FastMCP
from fastmcp.server.lifespan import lifespan as mcplifespan

from atlas.metadata import SERVICE_NAME
from atlas.services.arxiv import ArxivClient
from atlas.services.arxiv import initialise_arxiv_client as _initialise_arxiv_client
from atlas.telemetry.metrics import MCPMetrics
from atlas.telemetry.metrics import initialise_metrics as _initialise_metrics
from atlas.version import __version__

logger = logging.getLogger("atlas.mcp")


class LifespanServices:
    def __init__(
        self,
        arxiv: ArxivClient,
        metrics: MCPMetrics,
    ):
        self.arxiv = arxiv
        self.metrics = metrics

    def shutdown(self) -> None:
        self.arxiv.close()


class LifespanContext(TypedDict):
    services: LifespanServices


def initialise_arxiv_client() -> ArxivClient:
    logger.info("Initialising arXiv client")

    try:
        client = _initialise_arxiv_client()

    except Exception:
        logger.exception("Failed to initialise arXiv client")
        raise

    logger.info(
        "arXiv client initialised",
        extra={"config": client.config.model_dump()},
    )
    return client


def initialise_metrics() -> MCPMetrics:
    logger.info("Initialising MCP metrics")

    try:
        metrics = _initialise_metrics()

    except Exception:
        logger.exception("Failed to initialise MCP metrics")
        raise

    logger.info("MCP metrics initialised")
    return metrics


def initialise_lifespan_services() -> LifespanServices:
    arxiv_client = initialise_arxiv_client()
    otel_metrics = initialise_metrics()

    return LifespanServices(
        arxiv=arxiv_client,
        metrics=otel_metrics,
    )


@mcplifespan
async def lifespan(server: FastMCP) -> AsyncIterator[LifespanContext]:
    logger.info(
        "Starting %s (v%s) MCP server",
        SERVICE_NAME,
        __version__,
    )

    services = initialise_lifespan_services()

    logger.info(
        "%s (v%s) MCP server is ready",
        SERVICE_NAME,
        __version__,
    )

    try:
        yield {"services": services}

    finally:
        logger.info("Shutting down lifespan services")

        try:
            services.shutdown()

        except Exception:
            logger.warning(
                "Failed to shut down lifespan services",
                exc_info=True,
            )

        logger.info("Lifespan services shut down successfully")
