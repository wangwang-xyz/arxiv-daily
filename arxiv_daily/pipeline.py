"""Update orchestration: fetch, merge, and build the new store in memory."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from typing import Iterable

import arxiv

from .config import Settings
from .fetch import fetch_topic, make_client
from .models import Paper
from .storage import make_store, merge_papers, store_papers
from .topics import Topic, build_query, validate_topics

logger = logging.getLogger(__name__)


class UpdateError(RuntimeError):
    """Raised when an update cannot complete safely."""


@dataclass
class UpdateResult:
    selected_topics: list[str]
    counts: dict[str, int] = field(default_factory=dict)
    cutoffs: dict[str, str] = field(default_factory=dict)
    new_ids: list[str] = field(default_factory=list)
    updated_ids: list[str] = field(default_factory=list)
    total: int = 0


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso_utc(value: datetime) -> str:
    if value.tzinfo is None:
        raise ValueError("Timestamps must be timezone-aware")
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _select_topics(topics: list[Topic], selected_ids: Iterable[str] | None) -> list[Topic]:
    enabled = [topic for topic in topics if topic.enabled]
    if not selected_ids:
        if not enabled:
            raise UpdateError("No enabled topics. Enable at least one topic in topics.yaml")
        return enabled

    by_id = {topic.id: topic for topic in topics}
    selected: list[Topic] = []
    for topic_id in selected_ids:
        topic = by_id.get(topic_id)
        if topic is None:
            raise UpdateError(f"Unknown topic id: {topic_id}")
        if not topic.enabled:
            raise UpdateError(f"Topic is disabled: {topic_id}")
        if topic not in selected:
            selected.append(topic)
    if not selected:
        raise UpdateError("No topics selected")
    return selected


def run_update(
    settings: Settings,
    topics: list[Topic],
    store: dict,
    *,
    selected_ids: Iterable[str] | None = None,
    since: date | None = None,
    now: datetime | None = None,
    client: arxiv.Client | None = None,
) -> tuple[dict, UpdateResult]:
    """Fetch all selected topics or fail without returning partial state."""

    validate_topics(topics)
    selected = _select_topics(topics, selected_ids)
    current_now = now or _utc_now()
    run_timestamp = _iso_utc(current_now)
    existing_papers = store_papers(store)
    existing_topic_ids = {topic_id for paper in existing_papers for topic_id in paper.topics}

    client = client or make_client(settings)
    incoming: list[Paper] = []
    result = UpdateResult(selected_topics=[topic.id for topic in selected])
    errors: list[str] = []

    for topic in selected:
        if since is not None:
            cutoff = since
            max_results = settings.max_results_per_topic
        elif topic.id in existing_topic_ids:
            cutoff = current_now.date() - timedelta(days=settings.lookback_days)
            max_results = settings.max_results_per_topic
        else:
            cutoff = current_now.date() - timedelta(days=settings.bootstrap_days)
            max_results = settings.bootstrap_max_results_per_topic

        logger.info(
            "Fetching topic=%s since=%s max_results=%s query=%s",
            topic.id,
            cutoff.isoformat(),
            max_results,
            build_query(topic),
        )
        try:
            papers = fetch_topic(
                client,
                topic,
                cutoff_date=cutoff,
                max_results=max_results,
                added_at=run_timestamp,
            )
        except Exception as exc:  # noqa: BLE001 - report the provider failure verbatim
            logger.exception("Failed to fetch topic %s", topic.id)
            errors.append(f"{topic.id}: {exc}")
            continue
        result.counts[topic.id] = len(papers)
        result.cutoffs[topic.id] = cutoff.isoformat()
        incoming.extend(papers)

    if errors:
        raise UpdateError(
            "One or more topics failed; no files were written. " + " | ".join(errors)
        )

    merged, new_ids, updated_ids = merge_papers(existing_papers, incoming)
    result.new_ids = new_ids
    result.updated_ids = updated_ids
    result.total = len(merged)

    updated_at = store.get("meta", {}).get("updated_at")
    if new_ids or updated_ids:
        updated_at = run_timestamp

    new_store = make_store(merged, topics, updated_at)
    return new_store, result
