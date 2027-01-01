"""Render the compact bilingual README files from the canonical store."""

from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .config import Settings
from .models import Paper
from .storage import store_papers, write_if_changed
from .topics import Topic

README_I18N = {
    "zh": {
        "language_switch": "**简体中文** | [English](README.en.md)",
        "data_updated": "**数据更新：** {updated_at}",
        "archive": "**归档：** [浏览全部 {count} 篇论文]({url})",
        "setup_link": "**Fork 部署：** [Fork 与部署配置指南](SETUP.md)",
        "showing": "每个启用主题最多显示最新 {limit} 篇。下表由程序自动生成，编辑 `topics.yaml` 可调整主题范围。",
        "no_active": "没有启用主题。请在 `topics.yaml` 中将某个主题的 `enabled` 设为 `true`。",
        "topic_count": "_{count} 篇论文_ · [查看全部]({url})",
        "no_papers": "_该主题尚未收录论文。_",
        "table_header": "| 发表日期 | 标题 | 作者 | {links} |",
        "paper": "论文",
        "code": "代码",
        "links": "链接",
        "authors_unknown": "未知",
        "et_al": " 等",
        "not_collected": "尚未收录",
        "usage": "使用说明",
        "usage_file": "USAGE.md",
        "setup": "配置指南",
        "setup_file": "SETUP.md",
        "topics": "主题配置",
        "source": "源码",
        "credits": "受 [cv-arxiv-daily](https://github.com/Vincentqyw/cv-arxiv-daily) 启发的全新实现，Apache-2.0 许可。",
    },
    "en": {
        "language_switch": "[简体中文](README.md) | **English**",
        "data_updated": "**Data updated:** {updated_at}",
        "archive": "**Archive:** [Browse all {count} papers]({url})",
        "setup_link": "**Fork deployment:** [Fork and deployment setup guide](SETUP.en.md)",
        "showing": "Showing up to {limit} newest papers per enabled topic. The tables below are generated; edit `topics.yaml` to change coverage.",
        "no_active": "No active topics. Set `enabled: true` on a topic in `topics.yaml`.",
        "topic_count": "_{count} papers_ · [View all]({url})",
        "no_papers": "_No papers collected for this topic yet._",
        "table_header": "| Published | Title | Authors | {links} |",
        "paper": "Paper",
        "code": "Code",
        "links": "Links",
        "authors_unknown": "Unknown",
        "et_al": " et al.",
        "not_collected": "Not yet collected",
        "usage": "Usage",
        "usage_file": "USAGE.en.md",
        "setup": "Setup guide",
        "setup_file": "SETUP.en.md",
        "topics": "Topics",
        "source": "Source",
        "credits": "Clean rewrite inspired by [cv-arxiv-daily](https://github.com/Vincentqyw/cv-arxiv-daily), Apache-2.0.",
    },
}

WORD_JOINER = "&#8288;"


def _no_wrap_label(value: str) -> str:
    """Keep CJK link labels together in narrow GitHub Markdown table cells."""
    if any("\u4e00" <= character <= "\u9fff" for character in value):
        return WORD_JOINER.join(value)
    return value


def _md_text(value: str) -> str:
    text = html.escape(" ".join(value.split()), quote=False)
    for character in ("\\", "|", "*", "_", "[", "]", "`"):
        text = text.replace(character, "\\" + character)
    return text


def _authors(authors: list[str], i18n: dict[str, str], *, limit: int = 3) -> str:
    if not authors:
        return i18n["authors_unknown"]
    shown = authors[:limit]
    text = ", ".join(shown)
    if len(authors) > limit:
        text += i18n["et_al"]
    return _md_text(text)


def _format_updated_at(
    value: str | None, timezone_name: str, i18n: dict[str, str]
) -> str:
    if not value:
        return i18n["not_collected"]
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.astimezone(ZoneInfo(timezone_name)).strftime("%Y-%m-%d %H:%M %Z")
    except (ValueError, KeyError):
        return value


def _paper_rows(
    papers: list[Paper], limit: int, i18n: dict[str, str]
) -> list[str]:
    rows: list[str] = []
    for paper in papers[:limit]:
        title = _md_text(paper.title)
        links: list[str] = []
        if paper.abs_url:
            links.append(f"[{_no_wrap_label(i18n['paper'])}]({paper.abs_url})")
        if paper.code_url:
            links.append(f"[{_no_wrap_label(i18n['code'])}]({paper.code_url})")
        link_cell = "<br>".join(links) if links else "—"
        rows.append(
            f"| {paper.published} | {title} | {_authors(paper.authors, i18n)} | {link_cell} |"
        )
    return rows


def _site_url(settings: Settings, language: str, topic_id: str | None = None) -> str:
    url = settings.site_url(topic_id)
    if language == "en":
        url += ("&" if "?" in url else "?") + "lang=en"
    return url


def _topic_display_name(topic: Topic, language: str) -> str:
    if language == "zh" and topic.name_zh:
        if topic.name_zh.casefold() != topic.name.casefold():
            return f"{topic.name_zh}（{topic.name}）"
        return topic.name_zh
    return topic.name


def render_readme(
    settings: Settings,
    topics: list[Topic],
    store: dict,
    language: str = "zh",
) -> str:
    if language not in README_I18N:
        raise ValueError(f"Unsupported README language: {language!r}")
    i18n = README_I18N[language]

    papers = sorted(
        store_papers(store), key=lambda paper: (paper.published, paper.id), reverse=True
    )
    active_topics = [topic for topic in topics if topic.enabled]
    updated_at = _format_updated_at(
        store.get("meta", {}).get("updated_at"), settings.timezone, i18n
    )
    description = settings.description_zh if language == "zh" else settings.description

    lines: list[str] = [
        f"# {settings.title}",
        "",
        i18n["language_switch"],
        "",
        description,
        "",
        i18n["data_updated"].format(updated_at=updated_at),
        "",
        i18n["archive"].format(
            count=len(papers), url=_site_url(settings, language)
        ),
        "",
        i18n["setup_link"],
        "",
        i18n["showing"].format(limit=settings.readme_limit),
        "",
    ]

    if not active_topics:
        lines.extend([i18n["no_active"], ""])

    for topic in active_topics:
        topic_papers = [paper for paper in papers if topic.id in paper.topics]
        lines.extend(
            [
                f"## {_topic_display_name(topic, language)}",
                "",
                i18n["topic_count"].format(
                    count=len(topic_papers),
                    url=_site_url(settings, language, topic.id),
                ),
                "",
            ]
        )
        if not topic_papers:
            lines.extend([i18n["no_papers"], ""])
            continue
        lines.extend(
            [
                i18n["table_header"].format(
                    links=_no_wrap_label(i18n["links"])
                ),
                "| --- | --- | --- | --- |",
                *_paper_rows(topic_papers, settings.readme_limit, i18n),
                "",
            ]
        )

    lines.extend(
        [
            "---",
            f"[{i18n['usage']}]({i18n['usage_file']}) · "
            f"[{i18n['setup']}]({i18n['setup_file']}) · "
            f"[{i18n['topics']}]({settings.repository_url}/blob/main/topics.yaml) · "
            f"[{i18n['source']}]({settings.repository_url})",
            "",
            i18n["credits"],
            "",
        ]
    )
    return "\n".join(lines)


def english_readme_path(settings: Settings) -> Path:
    readme_path = Path(settings.readme_path)
    return readme_path.with_name(f"{readme_path.stem}.en{readme_path.suffix}")


def write_readme(settings: Settings, topics: list[Topic], store: dict) -> bool:
    zh_changed = write_if_changed(
        Path(settings.readme_path), render_readme(settings, topics, store, "zh")
    )
    en_changed = write_if_changed(
        english_readme_path(settings), render_readme(settings, topics, store, "en")
    )
    return zh_changed or en_changed
