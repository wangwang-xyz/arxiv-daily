"""Command line entry point."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from .config import ConfigError, load_settings
from .pipeline import UpdateError, UpdateResult, run_update
from .render import write_readme
from .storage import (
    StoreError,
    load_store,
    store_papers,
    write_store,
)
from .topics import (
    add_topic,
    load_topics,
    rename_topic,
    save_topics,
    set_topic_enabled,
    validate_topics,
)

logger = logging.getLogger(__name__)


def _parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Expected an ISO date such as 2026-12-31"
        ) from exc


def _topic_ids(value: str | None) -> list[str] | None:
    if not value:
        return None
    ids = [part.strip() for part in value.split(",") if part.strip()]
    if not ids:
        raise UpdateError("--topics did not contain any topic ids")
    return ids


def _write_outputs(settings, topics, store) -> tuple[bool, bool]:
    data_changed = write_store(store, settings.data_path)
    readme_changed = write_readme(settings, topics, store)
    return data_changed, readme_changed


def _write_step_summary(
    result: UpdateResult, *, data_changed: bool, readme_changed: bool
) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return

    lines = [
        "## ArXiv Daily update",
        "",
        f"- Topics scanned: {len(result.selected_topics)}",
        f"- New papers: {len(result.new_ids)}",
        f"- Updated papers: {len(result.updated_ids)}",
        f"- Total papers in archive: {result.total}",
        f"- Data file written: {'yes' if data_changed else 'no'}",
        f"- README written: {'yes' if readme_changed else 'no'}",
        "",
        "| Topic | Results in window |",
        "| --- | ---: |",
    ]
    for topic_id, count in result.counts.items():
        lines.append(f"| `{topic_id}` | {count} |")
    lines.append("")
    Path(summary_path).write_text("\n".join(lines), encoding="utf-8", newline="\n")


def _print_result(result: UpdateResult) -> None:
    print(f"Topics scanned: {len(result.selected_topics)}")
    for topic_id, count in result.counts.items():
        print(f"  {topic_id}: {count} results in window")
    print(f"New papers: {len(result.new_ids)}")
    print(f"Updated papers: {len(result.updated_ids)}")
    print(f"Total papers: {result.total}")


def handle_run(args: argparse.Namespace) -> int:
    settings = load_settings(args.config)
    topics = load_topics(settings.topics_path)
    store = load_store(settings.data_path)
    selected = _topic_ids(args.topics)
    now = datetime.now(timezone.utc)

    new_store, result = run_update(
        settings,
        topics,
        store,
        selected_ids=selected,
        since=args.since,
        now=now,
    )
    _print_result(result)
    if args.dry_run:
        print("Dry run: no files were written")
        return 0

    data_changed, readme_changed = _write_outputs(settings, topics, new_store)
    _write_step_summary(
        result, data_changed=data_changed, readme_changed=readme_changed
    )
    print(
        "Files written:",
        f"data={'yes' if data_changed else 'no'}",
        f"readme={'yes' if readme_changed else 'no'}",
    )
    return 0


def handle_build(args: argparse.Namespace) -> int:
    settings = load_settings(args.config)
    topics = load_topics(settings.topics_path)
    store = load_store(settings.data_path)
    from .storage import make_store

    rebuilt = make_store(
        store_papers(store),
        topics,
        store.get("meta", {}).get("updated_at"),
    )
    data_changed, readme_changed = _write_outputs(settings, topics, rebuilt)
    print(
        "Rebuilt outputs:",
        f"data={'yes' if data_changed else 'no'}",
        f"readme={'yes' if readme_changed else 'no'}",
    )
    return 0


def handle_topics_list(args: argparse.Namespace) -> int:
    settings = load_settings(args.config)
    topics = load_topics(settings.topics_path)
    enabled = sum(1 for topic in topics if topic.enabled)
    print(f"{len(topics)} topics ({enabled} enabled)")
    for topic in topics:
        state = "enabled" if topic.enabled else "disabled"
        label = topic.name
        if topic.name_zh:
            label += f" / {topic.name_zh}"
        print(f"  {topic.id:<24} {state:<8} {label}")
    return 0


def handle_topics_validate(args: argparse.Namespace) -> int:
    settings = load_settings(args.config)
    topics = validate_topics(load_topics(settings.topics_path))
    enabled = sum(1 for topic in topics if topic.enabled)
    print(f"{len(topics)} topics valid ({enabled} enabled)")
    return 0


def _load_for_edit(args: argparse.Namespace):
    settings = load_settings(args.config)
    topics = load_topics(settings.topics_path)
    return settings, topics


def handle_topics_add(args: argparse.Namespace) -> int:
    settings, topics = _load_for_edit(args)
    add_topic(
        topics,
        topic_id=args.id,
        name=args.name,
        name_zh=args.name_zh,
        any_terms=args.any_terms,
        all_terms=args.all_terms,
        exclude_terms=args.exclude_terms,
        categories=args.categories,
        enabled=not args.disabled,
    )
    save_topics(settings.topics_path, topics)
    print(f"Added topic {args.id!r}")
    return 0


def handle_topics_rename(args: argparse.Namespace) -> int:
    settings, topics = _load_for_edit(args)
    rename_topic(topics, args.id, args.name, name_zh=args.name_zh)
    save_topics(settings.topics_path, topics)
    print(f"Renamed topic {args.id!r} to {args.name!r}")
    return 0


def handle_topics_enable(args: argparse.Namespace) -> int:
    settings, topics = _load_for_edit(args)
    set_topic_enabled(topics, args.id, True)
    save_topics(settings.topics_path, topics)
    print(f"Enabled topic {args.id!r}")
    return 0


def handle_topics_disable(args: argparse.Namespace) -> int:
    settings, topics = _load_for_edit(args)
    set_topic_enabled(topics, args.id, False)
    save_topics(settings.topics_path, topics)
    print(f"Disabled topic {args.id!r}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="arxiv-daily",
        description="Collect arXiv papers by topic and publish a compact digest.",
    )
    parser.add_argument(
        "--config", default="config.yaml", help="Path to config.yaml (default: config.yaml)"
    )
    parser.add_argument(
        "--version", action="version", version="arxiv-daily 0.1.0"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Fetch papers and rebuild outputs")
    run_parser.add_argument(
        "--since",
        type=_parse_date,
        help="Fetch papers published on or after this ISO date",
    )
    run_parser.add_argument(
        "--topics", help="Comma-separated stable topic ids; defaults to all enabled"
    )
    run_parser.add_argument(
        "--dry-run", action="store_true", help="Fetch and report without writing files"
    )
    run_parser.set_defaults(handler=handle_run)

    build_parser = subparsers.add_parser(
        "build", help="Rebuild README and data metadata without fetching"
    )
    build_parser.set_defaults(handler=handle_build)

    topics_parser = subparsers.add_parser("topics", help="Manage topics.yaml")
    topic_subparsers = topics_parser.add_subparsers(dest="topics_command", required=True)

    list_parser = topic_subparsers.add_parser("list", help="List topics")
    list_parser.set_defaults(handler=handle_topics_list)

    validate_parser = topic_subparsers.add_parser("validate", help="Validate topics.yaml")
    validate_parser.set_defaults(handler=handle_topics_validate)

    add_parser = topic_subparsers.add_parser("add", help="Add a topic")
    add_parser.add_argument("--id", required=True, help="Stable lowercase id")
    add_parser.add_argument("--name", required=True, help="Display name")
    add_parser.add_argument("--name-zh", help="Optional Chinese display name")
    add_parser.add_argument(
        "--any", dest="any_terms", action="append", default=[], help="Any phrase to match"
    )
    add_parser.add_argument(
        "--all",
        dest="all_terms",
        action="append",
        default=[],
        help="Phrase that must also match",
    )
    add_parser.add_argument(
        "--exclude",
        dest="exclude_terms",
        action="append",
        default=[],
        help="Phrase to exclude",
    )
    add_parser.add_argument(
        "--category",
        dest="categories",
        action="append",
        default=[],
        help="Optional arXiv category, e.g. cs.RO",
    )
    add_parser.add_argument(
        "--disabled", action="store_true", help="Create the topic disabled"
    )
    add_parser.set_defaults(handler=handle_topics_add)

    rename_parser = topic_subparsers.add_parser("rename", help="Rename a topic")
    rename_parser.add_argument("id", help="Stable topic id")
    rename_parser.add_argument("name", help="New display name")
    rename_parser.add_argument(
        "--name-zh", help="Optional Chinese display name; pass an empty string to clear"
    )
    rename_parser.set_defaults(handler=handle_topics_rename)

    enable_parser = topic_subparsers.add_parser("enable", help="Enable a topic")
    enable_parser.add_argument("id", help="Stable topic id")
    enable_parser.set_defaults(handler=handle_topics_enable)

    disable_parser = topic_subparsers.add_parser("disable", help="Disable a topic")
    disable_parser.add_argument("id", help="Stable topic id")
    disable_parser.set_defaults(handler=handle_topics_disable)

    return parser


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="[%(levelname)s] %(message)s",
    )
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.handler(args))
    except (ConfigError, StoreError, UpdateError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
