import socket

from opentelemetry.sdk.resources import Resource, ResourceDetector
from opentelemetry.semconv.resource import ResourceAttributes

from atlas.metadata import SERVICE_NAME
from atlas.version import __version__


class HostResourceDetector(ResourceDetector):
    def detect(self) -> Resource:
        attributes = {
            ResourceAttributes.HOST_NAME: socket.gethostname(),
        }
        return Resource.create(attributes)


def create_resource() -> Resource:
    host_resource = HostResourceDetector().detect()
    resource = Resource.create(
        {
            ResourceAttributes.SERVICE_NAME: SERVICE_NAME,
            ResourceAttributes.SERVICE_VERSION: __version__,
        }
    )
    return host_resource.merge(resource)
