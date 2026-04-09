from __future__ import annotations

import logging
import os
import textwrap
from typing import Annotated

import arxiv
from fastmcp import Context
from fastmcp.dependencies import CurrentContext, Depends
from fastmcp.exceptions import ToolError
from fastmcp.tools import tool
from fastmcp.tools.tool import ToolResult
from pydantic import Field

from atlas.exceptions import InvalidParamsError
from atlas.services.arxiv import (
    ArxivAPIError,
    ArxivClient,
    ArxivParsingError,
    search_papers,
)

logger = logging.getLogger("atlas.mcp")

ARXIV_MAX_RESULTS = int(os.getenv("ARXIV_SEARCH_TOOL_MAX_RESULTS", "50"))


def get_arxiv_client(ctx: Context = CurrentContext()) -> ArxivClient:
    services = ctx.lifespan_context["services"]
    return services.arxiv


@tool(
    description=textwrap.dedent("""
    Search arXiv for academic research papers using field-specific
    filters such as title, author, or abstract.

    Tool Purpose
    ------------
    Use this tool when authoritative academic publications from arXiv
    are required. It is appropriate for retrieving primary research
    sources, identifying recent work in a domain, locating publications
    by specific authors, or discovering papers discussing particular
    methods, concepts, or research topics mentioned in abstracts.

    Search Behavior
    ---------------
    Search filters are constructed using structured field queries.
    If multiple fields are provided, they are combined using a logical
    AND, meaning all specified conditions must be satisfied. When multiple
    values are supplied within the same field (for example, a list of
    titles, authors, or abstract keywords), those values are combined
    using a logical OR.

    The `title` field matches terms appearing in the paper title,
    `author` matches names in the author list, and `abstract` searches
    for keywords appearing in the paper abstract.

    At least one of `title`, `author`, or `abstract` must be provided in
    order to construct a valid query.
    """),
    annotations={
        "title": "Search arXiv Papers",
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def search_arxiv_papers(
    title: Annotated[
        str | list[str] | None,
        Field(
            description=(
                "One or more keyword terms to match against the paper title. "
                "If a list is provided, papers matching any of the listed terms "
                "are included. Use this field to search by topic or method name."
            ),
        ),
    ] = None,
    author: Annotated[
        str | list[str] | None,
        Field(
            description=(
                "One or more author names to match against the paper's author list. "
                "Matches are performed using name or surname strings. "
                "If a list is provided, papers authored by any of the listed names "
                "are included."
            ),
        ),
    ] = None,
    abstract: Annotated[
        str | list[str] | None,
        Field(
            description=(
                "One or more keyword terms to match against the paper abstract. "
                "This searches within the abstract text for relevant concepts, "
                "methods, or research topics that may not appear in the title. "
                "If a list is provided, papers whose abstracts contain any of "
                "the listed terms are included."
            ),
        ),
    ] = None,
    max_results: Annotated[
        int,
        Field(
            description=(
                "Maximum number of papers to return. This limits the size of "
                f"the result set. The value must not exceed {ARXIV_MAX_RESULTS}."
            ),
            gt=0,
            le=ARXIV_MAX_RESULTS,
        ),
    ] = ARXIV_MAX_RESULTS,
    sort_by: Annotated[
        arxiv.SortCriterion,
        Field(
            description=(
                "Criterion used to sort search results. "
                "Defaults to 'submittedDate'. "
                "Use 'relevance' for broad exploratory searches or "
                "'submittedDate' to prioritize recent research."
            ),
        ),
    ] = arxiv.SortCriterion.SubmittedDate,
    sort_order: Annotated[
        arxiv.SortOrder,
        Field(
            description=(
                "Direction of sorting applied to the selected sort criterion. "
                "Defaults to 'descending', which prioritizes higher-ranked or "
                "more recent papers."
            ),
        ),
    ] = arxiv.SortOrder.Descending,
    client: arxiv.Client = Depends(get_arxiv_client),
) -> ToolResult:
    try:
        papers = search_papers(
            client=client,
            title=title,
            author=author,
            abstract=abstract,
            max_results=max_results,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    except InvalidParamsError as exc:
        logger.info(
            "Invalid tool arguments",
            extra={"arguments": exc.context},
        )
        raise

    except (ArxivAPIError, ArxivParsingError) as exc:
        raise ToolError(str(exc)) from exc

    except Exception as exc:
        logger.exception(
            "Unexpected error",
            extra={
                "arguments": {
                    "title": title,
                    "author": author,
                    "abstract": abstract,
                    "max_results": max_results,
                    "sort_by": sort_by,
                    "sort_order": sort_order,
                },
            },
        )
        raise ToolError(
            "An unexpected error occurred while retrieving research papers from arXiv."
        ) from exc

    return ToolResult(
        content=f"{len(papers)} research papers retrieved from arXiv.",
        structured_content={"result": papers},
        meta={"source": "arxiv"},
    )


def download_arxiv_papers(): ...
