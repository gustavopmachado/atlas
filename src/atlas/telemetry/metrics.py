from __future__ import annotations

import json
from typing import TYPE_CHECKING, Literal

from fastmcp.server.middleware import MiddlewareContext
from fastmcp.tools.tool import ToolResult
from opentelemetry import metrics
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import MetricReader, PeriodicExportingMetricReader
from opentelemetry.sdk.metrics.view import ExplicitBucketHistogramAggregation, View

from atlas.metadata import SERVICE_NAME
from atlas.telemetry.shared import create_resource
from atlas.version import __version__

if TYPE_CHECKING:
    from opentelemetry.metrics import Meter

_JSON_DUMPS_EXTRA_ARGS = {
    "separators": (",", ":"),
    "default": str,
}


class MCPToolMetrics:
    def __init__(self, meter: Meter):
        self.request_size = meter.create_histogram(
            name="tool.request.size",
            description="Size of MCP tool requests",
            unit="By",
        )

        self.calls = meter.create_counter(
            name="tool.calls",
            description="Total number of MCP tool calls",
            unit="request",
        )

        self.latency = meter.create_histogram(
            name="tool.duration",
            description="Duration of MCP tool request",
            unit="s",
        )

        self.active = meter.create_up_down_counter(
            name="tool.active",
            description="Number of active MCP tool requests",
            unit="request",
        )

        self.response_size = meter.create_histogram(
            name="tool.response.size",
            description="Size of MCP tool responses",
            unit="By",
        )

    @staticmethod
    def create_instrument_attributes(context: MiddlewareContext) -> dict[str, str]:
        return {"tool.name": context.message.name}

    def on_start(self, context: MiddlewareContext) -> None:
        attributes = self.create_instrument_attributes(context)
        self.active.add(1, attributes)

        payload = context.message.model_dump()
        size = len(json.dumps(payload, **_JSON_DUMPS_EXTRA_ARGS))
        self.request_size.record(size, attributes)

    def on_end(
        self,
        context: MiddlewareContext,
        *,
        result: ToolResult | None,
        status: Literal["success", "client error", "server error"],
        latency: float,
    ) -> None:
        attributes = self.create_instrument_attributes(context)

        self.calls.add(1, {**attributes, "status": status})
        self.latency.record(latency, {**attributes, "status": status})
        self.active.add(-1, attributes)

        if result is not None:
            payload = result.model_dump()
            size = len(json.dumps(payload, **_JSON_DUMPS_EXTRA_ARGS))
            self.response_size.record(size, attributes)


class MCPMetrics:
    def __init__(self, meter: Meter):
        self.tool = MCPToolMetrics(meter)


def create_metric_reader(export_interval: float | None = None) -> MetricReader:
    exporter = OTLPMetricExporter(
        endpoint="http://otel-collector:4317",
        insecure=True,
    )
    return PeriodicExportingMetricReader(
        exporter=exporter,
        export_interval_millis=export_interval,
    )


def create_metric_views() -> list[View]:
    return [
        View(
            instrument_name="tool.duration",
            aggregation=ExplicitBucketHistogramAggregation(
                (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5)
            ),
        ),
        View(
            instrument_name="tool.request.size",
            aggregation=ExplicitBucketHistogramAggregation(
                (100, 500, 1_000, 5_000, 10_000, 50_000, 100_000)
            ),
        ),
        View(
            instrument_name="tool.response.size",
            aggregation=ExplicitBucketHistogramAggregation(
                (100, 500, 1_000, 5_000, 10_000, 50_000, 100_000)
            ),
        ),
    ]


def create_meter(export_interval: float | None = None) -> Meter:
    resource = create_resource()
    reader = create_metric_reader(export_interval=export_interval)
    views = create_metric_views()
    provider = MeterProvider(
        resource=resource,
        metric_readers=[reader],
        views=views,
    )
    if not isinstance(metrics.get_meter_provider(), MeterProvider):
        metrics.set_meter_provider(provider)
    return metrics.get_meter(
        name=SERVICE_NAME,
        version=__version__,
    )


def initialise_metrics() -> MCPMetrics:
    meter = create_meter()
    return MCPMetrics(meter)
