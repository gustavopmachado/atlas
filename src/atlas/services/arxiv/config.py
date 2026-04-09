from __future__ import annotations

import os

from pydantic import BaseModel, Field


# TODO: configure to use native Pydantic env variavles
class ArxivConfig(BaseModel):
    # arXiv API parameters
    page_size: int = Field(default=100, gt=0, le=500)
    delay_seconds: float = Field(default=3.0, ge=3.0)
    max_retries: int = Field(default=3, ge=0, le=5)

    # HTTP connection parameters
    request_timeout: float = Field(default=60.0, gt=0)
    pool_maxsize: int = Field(default=10, gt=0)
    pool_connections: int = Field(default=5, gt=0)

    @classmethod
    def from_env(cls) -> ArxivConfig:
        return cls(
            page_size=int(os.getenv("ARXIV_CLIENT_PAGE_SIZE", "100")),
            delay_seconds=float(os.getenv("ARXIV_CLIENT_DELAY_SECONDS", "3.0")),
            max_retries=int(os.getenv("ARXIV_CLIENT_MAX_RETRIES", "3")),
            request_timeout=float(os.getenv("ARXIV_CLIENT_TIMEOUT", "60.0")),
            pool_connections=int(os.getenv("ARXIV_CLIENT_POOL_CONNECTIONS", "5")),
            pool_maxsize=int(os.getenv("ARXIV_CLIENT_POOL_MAXSIZE", "10")),
        )
