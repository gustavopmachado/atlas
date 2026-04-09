import logging

import uvicorn.config
from opentelemetry._logs import set_logger_provider
from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter
from opentelemetry.instrumentation.logging.handler import LoggingHandler
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor

from atlas.telemetry.shared import create_resource


def disable_uvicorn_logging_config():
    uvicorn.config.Config.configure_logging = lambda _: None


def create_logger_provider() -> LoggerProvider:
    resource = create_resource()
    provider = LoggerProvider(resource=resource)
    set_logger_provider(provider)

    exporter = OTLPLogExporter(insecure=True)
    processor = BatchLogRecordProcessor(exporter)
    provider.add_log_record_processor(processor)

    return provider


def setup_logging() -> None:
    disable_uvicorn_logging_config()

    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(logging.DEBUG)

    provider = create_logger_provider()

    handler = LoggingHandler(
        level=logging.DEBUG,
        logger_provider=provider,
    )
    root.addHandler(handler)
