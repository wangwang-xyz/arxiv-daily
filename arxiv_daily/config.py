"""Configuration loading and validation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml


class ConfigError(ValueError):
    """Raised when config.yaml or topics.yaml is invalid."""


def _positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ConfigError(f"{name} must be a positive integer")
    return value


def _positive_float(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ConfigError(f"{name} must be a non-negative number")
    return float(value)


def _text(value: Any, name: str, *, allow_empty: bool = False) -> str:
    if not isinstance(value, str):
        raise ConfigError(f"{name} must be a string")
    text = value.strip()
    if not allow_empty and not text:
        raise ConfigError(f"{name} must not be empty")
    return text


@dataclass(frozen=True)
class Settings:
    root: Path
    title: str
    description: str
    description_zh: str
    url: str
    repository_url: str
    timezone: str
    readme_limit: int
    lookback_days: int
    bootstrap_days: int
    max_results_per_topic: int
    bootstrap_max_results_per_topic: int
    delay_seconds: float
    retries: int
    topics_path: Path
    data_path: Path
    readme_path: Path

    def site_url(self, topic_id: str | None = None) -> str:
        base = self.url.rstrip("/") + "/"
        if topic_id:
            return f"{base}?topic={topic_id}"
        return base


def load_settings(path: str | Path = "config.yaml") -> Settings:
    config_path = Path(path).expanduser().resolve()
    if not config_path.is_file():
        raise ConfigError(f"Config file not found: {config_path}")

    try:
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"Could not parse {config_path.name}: {exc}") from exc

    if not isinstance(raw, dict):
        raise ConfigError(f"{config_path.name} must contain a YAML mapping")

    site = raw.get("site") or {}
    fetch = raw.get("fetch") or {}
    paths = raw.get("paths") or {}
    if not all(isinstance(section, dict) for section in (site, fetch, paths)):
        raise ConfigError("site, fetch, and paths must be YAML mappings")

    root = config_path.parent

    def resolve_path(key: str, default: str) -> Path:
        value = _text(paths.get(key, default), f"paths.{key}")
        candidate = Path(value).expanduser()
        if candidate.is_absolute():
            return candidate
        return (root / candidate).resolve()

    url = _text(site.get("url", ""), "site.url")
    if not url.startswith(("https://", "http://")):
        raise ConfigError("site.url must start with http:// or https://")
    repository = _text(site.get("repository", ""), "site.repository")
    if not repository.startswith(("https://", "http://")):
        raise ConfigError("site.repository must start with http:// or https://")

    lookback = _positive_int(fetch.get("lookback_days", 3), "fetch.lookback_days")
    bootstrap = _positive_int(fetch.get("bootstrap_days", 30), "fetch.bootstrap_days")
    if lookback > bootstrap:
        raise ConfigError("fetch.lookback_days must not exceed fetch.bootstrap_days")

    retries = _positive_int(fetch.get("retries", 3), "fetch.retries")

    timezone_name = _text(site.get("timezone", "UTC"), "site.timezone")
    try:
        ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ConfigError(f"Unknown timezone: {timezone_name!r}") from exc

    return Settings(
        root=root,
        title=_text(site.get("title", "ArXiv Daily"), "site.title"),
        description=_text(
            site.get("description", "Automatically collect and showcase arXiv papers."),
            "site.description",
        ),
        description_zh=_text(
            site.get(
                "description_zh",
                "按主题自动收集、归档并展示 arXiv 论文。",
            ),
            "site.description_zh",
        ),
        url=url.rstrip("/") + "/",
        repository_url=repository.rstrip("/"),
        timezone=timezone_name,
        readme_limit=_positive_int(site.get("readme_limit", 10), "site.readme_limit"),
        lookback_days=lookback,
        bootstrap_days=bootstrap,
        max_results_per_topic=_positive_int(
            fetch.get("max_results_per_topic", 500), "fetch.max_results_per_topic"
        ),
        bootstrap_max_results_per_topic=_positive_int(
            fetch.get("bootstrap_max_results_per_topic", 50),
            "fetch.bootstrap_max_results_per_topic",
        ),
        delay_seconds=_positive_float(
            fetch.get("delay_seconds", 3.0), "fetch.delay_seconds"
        ),
        retries=retries,
        topics_path=resolve_path("topics", "topics.yaml"),
        data_path=resolve_path("data", "docs/data/papers.json"),
        readme_path=resolve_path("readme", "README.md"),
    )
