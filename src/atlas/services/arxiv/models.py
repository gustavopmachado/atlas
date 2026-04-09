from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

if TYPE_CHECKING:
    import arxiv


class ResearchPaper(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        frozen=True,
        extra="ignore",
    )

    id: str | None = Field(
        default=None,
    )
    title: str | None = Field(
        default=None,
    )
    summary: str | None = Field(
        default=None,
    )
    author: str | None = Field(
        default=None,
    )
    authors: list[dict[str, str]] | None = Field(
        default=None,
    )
    updated: str | None = Field(
        default=None,
    )
    published: str | None = Field(
        default=None,
    )
    comment: str | None = Field(
        default=None,
        alias="arxiv_comment",
    )
    journal: str | None = Field(
        default=None,
        alias="arxiv_journal_ref",
    )
    doi: str | None = Field(
        default=None,
        alias="arxiv_doi",
    )
    primary_category: dict[str, str] | None = Field(
        default=None,
        alias="arxiv_primary_category",
    )

    @classmethod
    def from_arxiv(cls, result: arxiv.Result) -> ResearchPaper:
        return cls.model_validate(result._raw)
