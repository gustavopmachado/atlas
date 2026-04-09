import logging
import operator
from functools import reduce

import arxiv
from arxivql import Query as Q

from atlas.exceptions import InvalidParamsError
from atlas.services.arxiv.exceptions import ArxivAPIError, ArxivParsingError
from atlas.services.arxiv.models import ResearchPaper

logger = logging.getLogger("atlas.services.arxiv")


def _create_arxiv_field_query(
    field_name: str,
    field_value: str | list[str],
) -> str:
    query = getattr(Q, field_name)
    if isinstance(field_value, str):
        return query(field_value)
    return reduce(operator.or_, map(query, field_value))


def _create_arxiv_search_query(
    title: str | list[str] | None,
    author: str | list[str] | None,
    abstract: str | list[str] | None,
) -> str:
    if not any((title, author, abstract)):
        raise InvalidParamsError(
            "Cannot construct arXiv search query. At least one search "
            "field must be provided: `title`, `author`, or `abstract`.",
            title=title,
            author=author,
            abstract=abstract,
        )

    query_parameters = {
        "title": title,
        "author": author,
        "abstract": abstract,
    }
    query = [
        _create_arxiv_field_query(field, value)
        for field, value in query_parameters.items()
        if value is not None
    ]
    return reduce(operator.and_, query)


# NOTE: Caching incorrect due to arxiv.Client not being hashable
# @lru_cache
def search_papers(
    client: arxiv.Client,
    title: str | list[str] | None,
    author: str | list[str] | None,
    abstract: str | list[str] | None,
    max_results: int,
    sort_by: arxiv.SortCriterion,
    sort_order: arxiv.SortOrder,
) -> list[ResearchPaper]:
    query = _create_arxiv_search_query(
        title=title,
        author=author,
        abstract=abstract,
    )

    arguments = {
        "title": title,
        "author": author,
        "abstract": abstract,
        "max_results": max_results,
        "sort_by": sort_by,
        "sort_order": sort_order,
    }

    logger.info(
        "arXiv query constructed",
        extra={
            "arguments": arguments,
            "query": query.content,
        },
    )

    try:
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=sort_by,
            sort_order=sort_order,
        )
        results = list(client.results(search))

        logger.info(
            "arXiv search completed",
            extra={
                "arguments": arguments,
                "query": query.content,
                "results_count": len(results),
            },
        )

    except Exception as exc:
        logger.exception(
            "arXiv API request failed",
            extra={
                "arguments": arguments,
                "query": query.content,
            },
        )
        raise ArxivAPIError(
            f"Failed to retrieve research papers from arXiv for the query {query!r}.",
        ) from exc

    try:
        papers = [ResearchPaper.from_arxiv(result) for result in results]

    except Exception as exc:
        logger.exception(
            "arXiv result transformation failed",
            extra={
                "arguments": arguments,
                "query": query.content,
                "results_count": len(results),
            },
        )
        raise ArxivParsingError(
            "arXiv results were retrieved successfully but could not be "
            "converted into structured ResearchPaper objects.",
        ) from exc

    return papers
