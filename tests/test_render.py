from pathlib import Path

from arxiv_daily.render import render_readme
from arxiv_daily.storage import make_store
from arxiv_daily.topics import Topic

from tests.helpers import make_paper, make_settings


def test_readme_only_shows_enabled_topics_and_recent_rows(tmp_path: Path) -> None:
    settings = make_settings(tmp_path, readme_limit=2)
    topics = [
        Topic(id="slam", name="SLAM", any=["SLAM"]),
        Topic(id="old", name="Old Topic", enabled=False, any=["old"]),
    ]
    papers = [
        make_paper(
            "2501.00004",
            topics=["slam"],
            published="2027-01-04",
            title="A | B *test* & More",
            authors=["A", "B", "C", "D", "E"],
            code_url="https://github.com/acme/project",
        ),
        make_paper("2501.00003", topics=["slam"], published="2027-01-03"),
        make_paper("2501.00002", topics=["slam"], published="2027-01-02"),
        make_paper("2501.00001", topics=["old"], published="2027-01-01"),
    ]
    store = make_store(papers, topics, "2027-01-01T19:00:00Z")
    readme = render_readme(settings, topics, store)

    assert "## SLAM" in readme
    assert "## Old Topic" not in readme
    assert "A \\| B \\*test\\* &amp; More" in readme
    assert "A, B, C et al." in readme
    assert "[Code](https://github.com/acme/project)" in readme
    assert "2027-01-04" in readme
    assert "2027-01-03" in readme
    assert "| 2027-01-02 |" not in readme
    assert readme.count("| 2027-01-") == 2
    assert "2027-01-02 03:00 CST" in readme
    assert "[View all](https://example.test/arxiv-daily/?topic=slam)" in readme


def test_readme_sort_uses_published_not_updated(tmp_path: Path) -> None:
    settings = make_settings(tmp_path, readme_limit=1)
    topics = [Topic(id="slam", name="SLAM", any=["SLAM"])]
    papers = [
        make_paper(
            "2501.00001",
            published="2027-01-05",
            updated="2026-01-01",
            title="Newer publication",
        ),
        make_paper(
            "2501.00002",
            published="2026-12-31",
            updated="2027-12-31",
            title="Newer update",
        ),
    ]
    store = make_store(papers, topics, "2027-01-01T00:00:00Z")
    readme = render_readme(settings, topics, store)
    assert "Newer publication" in readme
    assert "Newer update" not in readme


def test_readme_handles_no_topics_and_no_papers(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    disabled = [Topic(id="old", name="Old", enabled=False, any=["old"])]
    store = make_store([], disabled, None)
    readme = render_readme(settings, disabled, store)
    assert "No active topics" in readme
    assert "Not yet collected" in readme

    active = [Topic(id="slam", name="SLAM", any=["SLAM"])]
    store = make_store([], active, None)
    readme = render_readme(settings, active, store)
    assert "## SLAM" in readme
    assert "No papers collected for this topic yet." in readme
