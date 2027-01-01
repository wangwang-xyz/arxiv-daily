"""Canonical JSON storage and deterministic paper merging."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Iterable

from .models import Paper
from .topics import Topic

SCHEMA_VERSION = 1


class StoreError(ValueError):
    """Raised when the local paper store is malformed."""


def empty_store() -> dict:
    return {
        "meta": {
            "schema_version": SCHEMA_VERSION,
            "updated_at": None,
            "topics": [],
        },
        "papers": [],
    }


def load_store(path: str | Path) -> dict:
    data_path = Path(path)
    if not data_path.exists():
        return empty_store()

    try:
        raw = json.loads(data_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StoreError(f"Could not read {data_path}: {exc}") from exc

    if not isinstance(raw, dict):
        raise StoreError(f"{data_path} must contain a JSON object")
    meta = raw.get("meta")
    papers = raw.get("papers")
    if not isinstance(meta, dict) or not isinstance(papers, list):
        raise StoreError(f"{data_path} must contain 'meta' and a 'papers' list")
    if meta.get("schema_version", SCHEMA_VERSION) != SCHEMA_VERSION:
        raise StoreError(
            f"Unsupported data schema version: {meta.get('schema_version')!r}"
        )
    if not isinstance(meta.get("topics", []), list):
        raise StoreError("meta.topics must be a list")

    seen: set[str] = set()
    for entry in papers:
        if not isinstance(entry, dict):
            raise StoreError("Every paper must be a JSON object")
        try:
            paper = Paper.from_dict(entry)
        except (KeyError, TypeError) as exc:
            raise StoreError(f"Invalid paper entry: {exc}") from exc
        if paper.id in seen:
            raise StoreError(f"Duplicate paper id in store: {paper.id}")
        seen.add(paper.id)

    store = copy.deepcopy(raw)
    store["meta"]["schema_version"] = SCHEMA_VERSION
    store["meta"].setdefault("updated_at", None)
    store["meta"].setdefault("topics", [])
    return store


def store_papers(store: dict) -> list[Paper]:
    return [Paper.from_dict(entry) for entry in store.get("papers", [])]


def topic_catalog(topics: Iterable[Topic], papers: Iterable[Paper]) -> list[dict]:
    """Display metadata for configured topics plus any topic found in old papers."""

    catalog: list[dict] = []
    seen: set[str] = set()
    for topic in topics:
        seen.add(topic.id)
        entry = {"id": topic.id, "name": topic.name, "enabled": topic.enabled}
        if topic.name_zh:
            entry["name_zh"] = topic.name_zh
        catalog.append(entry)
    extra = {
        topic_id
        for paper in papers
        for topic_id in paper.topics
        if topic_id not in seen
    }
    for topic_id in sorted(extra):
        catalog.append({"id": topic_id, "name": topic_id, "enabled": False})
    return catalog


def make_store(
    papers: Iterable[Paper],
    topics: Iterable[Topic],
    updated_at: str | None,
) -> dict:
    paper_list = sorted(papers, key=lambda paper: (paper.published, paper.id), reverse=True)
    return {
        "meta": {
            "schema_version": SCHEMA_VERSION,
            "updated_at": updated_at,
            "topics": topic_catalog(topics, paper_list),
        },
        "papers": [paper.to_dict() for paper in paper_list],
    }


def dump_store(store: dict) -> str:
    return json.dumps(store, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def write_if_changed(path: str | Path, text: str) -> bool:
    target = Path(path)
    if target.exists() and target.read_text(encoding="utf-8") == text:
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    return True


def write_store(store: dict, path: str | Path) -> bool:
    return write_if_changed(path, dump_store(store))


def merge_papers(existing: Iterable[Paper], incoming: Iterable[Paper]) -> tuple[list[Paper], list[str], list[str]]:
    """Upsert incoming papers and return (papers, new_ids, updated_ids)."""

    by_id: dict[str, Paper] = {paper.id: copy.deepcopy(paper) for paper in existing}
    incoming_by_id: dict[str, Paper] = {}

    for paper in incoming:
        candidate = copy.deepcopy(paper)
        candidate.topics = sorted(set(candidate.topics))
        if candidate.id in incoming_by_id:
            current = incoming_by_id[candidate.id]
            current.topics = sorted(set(current.topics) | set(candidate.topics))
            current.code_url = current.code_url or candidate.code_url
            continue
        incoming_by_id[candidate.id] = candidate

    new_ids: list[str] = []
    updated_ids: list[str] = []
    for paper_id, candidate in incoming_by_id.items():
        current = by_id.get(paper_id)
        if current is None:
            by_id[paper_id] = candidate
            new_ids.append(paper_id)
            continue

        merged = copy.deepcopy(candidate)
        merged.added_at = current.added_at
        merged.topics = sorted(set(current.topics) | set(candidate.topics))
        if merged.to_dict() != current.to_dict():
            by_id[paper_id] = merged
            updated_ids.append(paper_id)

    merged_papers = sorted(
        by_id.values(), key=lambda paper: (paper.published, paper.id), reverse=True
    )
    return merged_papers, sorted(new_ids), sorted(updated_ids)
