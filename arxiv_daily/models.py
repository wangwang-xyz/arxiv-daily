"""Shared data models."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class Paper:
    """A single arXiv paper, stored once and tagged with topic ids."""

    id: str
    title: str
    authors: list[str]
    summary: str
    published: str
    updated: str
    primary_category: str
    categories: list[str]
    comment: str | None
    abs_url: str
    pdf_url: str
    code_url: str | None
    topics: list[str]
    added_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Paper":
        return cls(
            id=str(data["id"]),
            title=str(data.get("title", "")),
            authors=[str(value) for value in data.get("authors", [])],
            summary=str(data.get("summary", "")),
            published=str(data["published"]),
            updated=str(data.get("updated", data["published"])),
            primary_category=str(data.get("primary_category", "")),
            categories=[str(value) for value in data.get("categories", [])],
            comment=data.get("comment"),
            abs_url=str(data["abs_url"]),
            pdf_url=str(data["pdf_url"]),
            code_url=data.get("code_url"),
            topics=[str(value) for value in data.get("topics", [])],
            added_at=str(data["added_at"]),
        )
