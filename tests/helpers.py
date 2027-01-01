from __future__ import annotations

from pathlib import Path

from arxiv_daily.config import Settings
from arxiv_daily.models import Paper


def make_settings(tmp_path: Path, *, readme_limit: int = 10) -> Settings:
    root = Path(tmp_path)
    return Settings(
        root=root,
        title="ArXiv Daily",
        description="Test digest",
        description_zh="测试摘要",
        url="https://example.test/arxiv-daily/",
        repository_url="https://github.com/example/arxiv-daily",
        timezone="Asia/Shanghai",
        readme_limit=readme_limit,
        lookback_days=3,
        bootstrap_days=30,
        max_results_per_topic=50,
        bootstrap_max_results_per_topic=10,
        delay_seconds=0.0,
        retries=1,
        topics_path=root / "topics.yaml",
        data_path=root / "docs" / "data" / "papers.json",
        readme_path=root / "README.md",
    )


def make_paper(
    paper_id: str,
    *,
    topics: list[str] | None = None,
    published: str = "2027-01-01",
    updated: str | None = None,
    added_at: str = "2027-01-02T00:00:00Z",
    title: str = "A paper",
    authors: list[str] | None = None,
    code_url: str | None = None,
) -> Paper:
    return Paper(
        id=paper_id,
        title=title,
        authors=authors or ["Ada Lovelace"],
        summary="An abstract.",
        published=published,
        updated=updated or published,
        primary_category="cs.CV",
        categories=["cs.CV"],
        comment=None,
        abs_url=f"https://arxiv.org/abs/{paper_id}",
        pdf_url=f"https://arxiv.org/pdf/{paper_id}",
        code_url=code_url,
        topics=topics or ["slam"],
        added_at=added_at,
    )
