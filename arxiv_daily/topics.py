"""Topic registry: stable ids, display names, enabled flags, and queries."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

import yaml

from .config import ConfigError

TOPIC_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
CATEGORY_RE = re.compile(r"^[a-z][a-z-]*\.[A-Za-z][A-Za-z-]*$")
ALLOWED_FIELDS = {
    "id",
    "name",
    "name_zh",
    "enabled",
    "any",
    "all",
    "all_groups",
    "exclude",
    "categories",
}


def _terms(value: Any, field_name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ConfigError(f"{field_name} must be a list of strings")
    terms: list[str] = []
    seen: set[str] = set()
    for item in value:
        if not isinstance(item, str):
            raise ConfigError(f"{field_name} must contain only strings")
        term = item.strip()
        if not term:
            raise ConfigError(f"{field_name} must not contain an empty value")
        if "\n" in term or "\r" in term:
            raise ConfigError(f"{field_name} values must be single-line text")
        if '"' in term:
            raise ConfigError(f'{field_name} values must not contain double quotes: {term!r}')
        if term in seen:
            raise ConfigError(f"Duplicate value in {field_name}: {term!r}")
        seen.add(term)
        terms.append(term)
    return terms


def _categories(value: Any) -> list[str]:
    items = _terms(value, "categories")
    for item in items:
        if not CATEGORY_RE.fullmatch(item):
            raise ConfigError(
                f"Invalid arXiv category {item!r}; expected a value such as cs.RO or cs.CV"
            )
    return items


def _term_groups(value: Any, field_name: str) -> list[list[str]]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ConfigError(f"{field_name} must be a list of term lists")
    groups: list[list[str]] = []
    for index, raw_group in enumerate(value, start=1):
        if not isinstance(raw_group, list):
            raise ConfigError(f"{field_name} group #{index} must be a list of strings")
        group = _terms(raw_group, f"{field_name} group #{index}")
        if not group:
            raise ConfigError(f"{field_name} group #{index} must not be empty")
        groups.append(group)
    return groups


@dataclass
class Topic:
    id: str
    name: str
    name_zh: str | None = None
    enabled: bool = True
    any: list[str] = field(default_factory=list)
    all: list[str] = field(default_factory=list)
    all_groups: list[list[str]] = field(default_factory=list)
    exclude: list[str] = field(default_factory=list)
    categories: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "id": self.id,
            "name": self.name,
            "enabled": self.enabled,
        }
        if self.name_zh:
            data["name_zh"] = self.name_zh
        for key in ("any", "all", "all_groups", "exclude", "categories"):
            value = getattr(self, key)
            if value:
                data[key] = value
        return data


def _validate_topic(topic: Topic) -> Topic:
    if not isinstance(topic.id, str) or not TOPIC_ID_RE.fullmatch(topic.id):
        raise ConfigError(
            f"Invalid topic id {topic.id!r}; use lowercase letters, digits, and single hyphens"
        )
    if not isinstance(topic.name, str) or not topic.name.strip():
        raise ConfigError(f"Topic {topic.id!r} must have a non-empty name")
    if topic.name_zh is not None:
        if not isinstance(topic.name_zh, str):
            raise ConfigError(f"Topic {topic.id!r}: name_zh must be a string")
        topic.name_zh = topic.name_zh.strip() or None
    if not isinstance(topic.enabled, bool):
        raise ConfigError(f"Topic {topic.id!r}: enabled must be true or false")
    if not (topic.any or topic.all or topic.all_groups or topic.categories):
        raise ConfigError(
            f"Topic {topic.id!r} needs at least one of: any, all, all_groups, categories"
        )
    _terms(topic.any, f"{topic.id}.any")
    _terms(topic.all, f"{topic.id}.all")
    _term_groups(topic.all_groups, f"{topic.id}.all_groups")
    _terms(topic.exclude, f"{topic.id}.exclude")
    _categories(topic.categories)
    return topic


def validate_topics(topics: Iterable[Topic]) -> list[Topic]:
    validated: list[Topic] = []
    seen: set[str] = set()
    for topic in topics:
        topic = _validate_topic(topic)
        if topic.id in seen:
            raise ConfigError(f"Duplicate topic id: {topic.id!r}")
        seen.add(topic.id)
        validated.append(topic)
    if not validated:
        raise ConfigError("At least one topic is required")
    return validated


def load_topics(path: str | Path) -> list[Topic]:
    topics_path = Path(path).expanduser().resolve()
    if not topics_path.is_file():
        raise ConfigError(f"Topics file not found: {topics_path}")

    try:
        raw = yaml.safe_load(topics_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"Could not parse {topics_path.name}: {exc}") from exc

    if not isinstance(raw, dict) or not isinstance(raw.get("topics"), list):
        raise ConfigError(f"{topics_path.name} must contain a 'topics' list")

    topics: list[Topic] = []
    for index, entry in enumerate(raw["topics"], start=1):
        if not isinstance(entry, dict):
            raise ConfigError(f"Topic #{index} must be a mapping")
        unknown = set(entry) - ALLOWED_FIELDS
        if unknown:
            names = ", ".join(sorted(unknown))
            raise ConfigError(f"Topic #{index} has unsupported fields: {names}")
        if "id" not in entry or "name" not in entry:
            raise ConfigError(f"Topic #{index} requires both id and name")
        enabled = entry.get("enabled", True)
        if not isinstance(enabled, bool):
            raise ConfigError(f"Topic {entry.get('id')!r}: enabled must be true or false")
        topics.append(
            Topic(
                id=entry["id"].strip() if isinstance(entry["id"], str) else entry["id"],
                name=entry["name"].strip() if isinstance(entry["name"], str) else entry["name"],
                name_zh=entry.get("name_zh"),
                enabled=enabled,
                any=_terms(entry.get("any"), f"{entry.get('id')}.any"),
                all=_terms(entry.get("all"), f"{entry.get('id')}.all"),
                all_groups=_term_groups(
                    entry.get("all_groups"), f"{entry.get('id')}.all_groups"
                ),
                exclude=_terms(entry.get("exclude"), f"{entry.get('id')}.exclude"),
                categories=_categories(entry.get("categories")),
            )
        )
    return validate_topics(topics)


def save_topics(path: str | Path, topics: Iterable[Topic]) -> None:
    topics_path = Path(path)
    validated = validate_topics(list(topics))
    payload = {"topics": [topic.to_dict() for topic in validated]}
    text = yaml.safe_dump(
        payload,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=100,
    )
    topics_path.write_text(text, encoding="utf-8", newline="\n")


def query_phrase(term: str) -> str:
    return f'all:"{term}"'


def build_query(topic: Topic) -> str:
    """Build an arXiv API boolean query from structured, user-editable fields."""

    _validate_topic(topic)
    parts: list[str] = []
    if topic.all:
        parts.append("(" + " AND ".join(query_phrase(term) for term in topic.all) + ")")
    for group in topic.all_groups:
        parts.append("(" + " OR ".join(query_phrase(term) for term in group) + ")")
    if topic.any:
        parts.append("(" + " OR ".join(query_phrase(term) for term in topic.any) + ")")
    if topic.categories:
        parts.append(
            "(" + " OR ".join(f"cat:{category}" for category in topic.categories) + ")"
        )

    query = " AND ".join(parts)
    if topic.exclude:
        query = (
            "("
            + query
            + ") ANDNOT ("
            + " OR ".join(query_phrase(term) for term in topic.exclude)
            + ")"
        )
    return query


def add_topic(
    topics: list[Topic],
    *,
    topic_id: str,
    name: str,
    name_zh: str | None = None,
    any_terms: Iterable[str] = (),
    all_terms: Iterable[str] = (),
    exclude_terms: Iterable[str] = (),
    categories: Iterable[str] = (),
    enabled: bool = True,
) -> Topic:
    if any(existing.id == topic_id for existing in topics):
        raise ConfigError(f"Topic id already exists: {topic_id!r}")
    topic = Topic(
        id=topic_id.strip(),
        name=name.strip(),
        name_zh=name_zh,
        enabled=enabled,
        any=_terms(list(any_terms), f"{topic_id}.any"),
        all=_terms(list(all_terms), f"{topic_id}.all"),
        exclude=_terms(list(exclude_terms), f"{topic_id}.exclude"),
        categories=_categories(list(categories)),
    )
    topics.append(_validate_topic(topic))
    validate_topics(topics)
    return topic


def find_topic(topics: list[Topic], topic_id: str) -> Topic:
    for topic in topics:
        if topic.id == topic_id:
            return topic
    raise ConfigError(f"Unknown topic id: {topic_id!r}")


def rename_topic(
    topics: list[Topic],
    topic_id: str,
    name: str,
    *,
    name_zh: str | None = None,
) -> Topic:
    topic = find_topic(topics, topic_id)
    if not name.strip():
        raise ConfigError("Topic name must not be empty")
    topic.name = name.strip()
    if name_zh is not None:
        topic.name_zh = name_zh.strip() or None
    return topic


def set_topic_enabled(topics: list[Topic], topic_id: str, enabled: bool) -> Topic:
    topic = find_topic(topics, topic_id)
    topic.enabled = enabled
    return topic
