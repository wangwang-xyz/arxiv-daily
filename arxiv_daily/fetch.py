"""Fetch arXiv papers and turn SDK results into the canonical model."""

from __future__ import annotations

import re
from datetime import date

import arxiv

from .config import Settings
from .models import Paper
from .topics import Topic, build_query

VERSION_RE = re.compile(r"v\d+$")
CODE_URL_RE = re.compile(
    r"(?:https?://)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)",
    re.IGNORECASE,
)


def normalize_whitespace(value: str | None) -> str:
    if not value:
        return ""
    return " ".join(value.split())


def strip_version(short_id: str) -> str:
    return VERSION_RE.sub("", short_id)


def extract_code_url(*texts: str | None) -> str | None:
    """Return a GitHub repository explicitly mentioned by the authors, if any."""

    for text in texts:
        if not text:
            continue
        match = CODE_URL_RE.search(text)
        if match:
            owner, repository = match.group(1), match.group(2)
            repository = repository.rstrip(".,;:")
            if repository and not repository.endswith(".git"):
                return f"https://github.com/{owner}/{repository}"
            if repository.endswith(".git"):
                return f"https://github.com/{owner}/{repository[:-4]}"
    return None


def make_client(settings: Settings) -> arxiv.Client:
    return arxiv.Client(
        # arXiv can return HTTP 500 for valid multi-clause queries when a
        # single page asks for 100 results; 50 is accepted by the API.
        page_size=50,
        delay_seconds=settings.delay_seconds,
        num_retries=settings.retries,
    )


def paper_from_result(result: arxiv.Result, topic_ids: list[str], added_at: str) -> Paper:
    paper_id = strip_version(result.get_short_id())
    summary = normalize_whitespace(result.summary)
    comment = normalize_whitespace(result.comment) or None
    return Paper(
        id=paper_id,
        title=normalize_whitespace(result.title),
        authors=[str(author) for author in result.authors],
        summary=summary,
        published=result.published.date().isoformat(),
        updated=result.updated.date().isoformat(),
        primary_category=str(result.primary_category),
        categories=[str(category) for category in result.categories],
        comment=comment,
        abs_url=f"https://arxiv.org/abs/{paper_id}",
        pdf_url=f"https://arxiv.org/pdf/{paper_id}",
        code_url=extract_code_url(comment, summary),
        topics=sorted(set(topic_ids)),
        added_at=added_at,
    )


def fetch_topic(
    client: arxiv.Client,
    topic: Topic,
    *,
    cutoff_date: date,
    max_results: int,
    added_at: str,
) -> list[Paper]:
    """Fetch newest results for a topic, stopping at the cutoff date."""

    search = arxiv.Search(
        query=build_query(topic),
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )
    papers: list[Paper] = []
    for result in client.results(search):
        if result.published.date() < cutoff_date:
            break
        papers.append(paper_from_result(result, [topic.id], added_at))
    return papers
