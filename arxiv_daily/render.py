"""Render the compact README from the canonical store."""

from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .config import Settings
from .models import Paper
from .storage import store_papers
from .topics import Topic


def _md_text(value: str) -> str:
    text = html.escape(" ".join(value.split()), quote=False)
    for character in ("\\", "|", "*", "_", "[", "]", "`"):
        text = text.replace(character, "\\" + character)
    return text


def _authors(authors: list[str], *, limit: int = 3) -> str:
    if not authors:
        return "Unknown"
    shown = authors[:limit]
    text = ", ".join(shown)
    if len(authors) > limit:
        text += " et al."
    return _md_text(text)


def _format_updated_at(value: str | None, timezone_name: str) -> str:
    if not value:
        return "Not yet collected"
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.astimezone(ZoneInfo(timezone_name)).strftime("%Y-%m-%d %H:%M %Z")
    except (ValueError, KeyError):
        return value


def _paper_rows(papers: list[Paper], limit: int) -> list[str]:
    rows: list[str] = []
    for paper in papers[:limit]:
        title = _md_text(paper.title)
        title_link = f"[{title}]({paper.abs_url})" if paper.abs_url else title
        code = f"[Code]({paper.code_url})" if paper.code_url else "—"
        rows.append(
            f"| {paper.published} | {title_link} | {_authors(paper.authors)} | {code} |"
        )
    return rows


def render_readme(settings: Settings, topics: list[Topic], store: dict) -> str:
    papers = sorted(
        store_papers(store), key=lambda paper: (paper.published, paper.id), reverse=True
    )
    active_topics = [topic for topic in topics if topic.enabled]
    updated_at = _format_updated_at(
        store.get("meta", {}).get("updated_at"), settings.timezone
    )

    lines: list[str] = [
        f"# {settings.title}",
        "",
        settings.description,
        "",
        f"**Data updated:** {updated_at}  ",
        f"**Archive:** [Browse all {len(papers)} papers]({settings.site_url()})",
        "",
        f"Showing up to {settings.readme_limit} newest papers per enabled topic. "
        "The tables below are generated; edit `topics.yaml` to change coverage.",
        "",
    ]

    if not active_topics:
        lines.extend(
            [
                "No active topics. Set `enabled: true` on a topic in `topics.yaml`.",
                "",
            ]
        )

    for topic in active_topics:
        topic_papers = [paper for paper in papers if topic.id in paper.topics]
        lines.extend(
            [
                f"## {topic.name}",
                "",
                f"_{len(topic_papers)} papers_ · [View all]({settings.site_url(topic.id)})",
                "",
            ]
        )
        if not topic_papers:
            lines.extend(["_No papers collected for this topic yet._", ""])
            continue
        lines.extend(
            [
                "| Published | Title | Authors | Code |",
                "| --- | --- | --- | --- |",
                *_paper_rows(topic_papers, settings.readme_limit),
                "",
            ]
        )

    lines.extend(
        [
            "---",
            f"[Usage](USAGE.md) · [Topics]({settings.repository_url}/blob/main/topics.yaml) · "
            f"[Source]({settings.repository_url})",
            "",
            "Clean rewrite inspired by "
            "[cv-arxiv-daily](https://github.com/Vincentqyw/cv-arxiv-daily), Apache-2.0.",
            "",
        ]
    )
    return "\n".join(lines)


def write_readme(settings: Settings, topics: list[Topic], store: dict) -> bool:
    from .storage import write_if_changed

    return write_if_changed(
        Path(settings.readme_path), render_readme(settings, topics, store)
    )
