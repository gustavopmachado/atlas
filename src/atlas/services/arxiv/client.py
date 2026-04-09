from typing import Any

import arxiv
import requests
from requests.adapters import HTTPAdapter

from atlas.services.arxiv.config import ArxivConfig


class ArxivHTTPSession(requests.Session):
    def __init__(
        self,
        timeout: float,
        pool_connections: int,
        pool_maxsize: int,
    ):
        super().__init__()
        self._timeout = timeout
        http_adapter = HTTPAdapter(
            pool_connections=pool_connections,
            pool_maxsize=pool_maxsize,
            pool_block=True,
        )
        self.mount("https://", http_adapter)
        self.mount("http://", http_adapter)

    def request(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> requests.Response:
        kwargs.setdefault("timeout", self._timeout)
        return super().request(*args, **kwargs)


class ArxivClient(arxiv.Client):
    def __init__(self, config: ArxivConfig):
        self._config = config
        super().__init__(
            page_size=config.page_size,
            delay_seconds=config.delay_seconds,
            num_retries=config.max_retries,
        )
        self._session = ArxivHTTPSession(
            timeout=config.request_timeout,
            pool_connections=config.pool_connections,
            pool_maxsize=config.pool_maxsize,
        )

    @property
    def config(self) -> ArxivConfig:
        return self._config

    def close(self) -> None:
        self._session.close()


def initialise_arxiv_client() -> ArxivClient:
    config = ArxivConfig.from_env()
    return ArxivClient(config)
