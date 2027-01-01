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
    assert "A, B, C 等" in readme
    assert "| 发表日期 | 标题 | 作者 | 链&#8288;接 |" in readme
    assert (
        "| 2027-01-04 | A \\| B \\*test\\* &amp; More | A, B, C 等 | "
        "[论&#8288;文](https://arxiv.org/abs/2501.00004)<br>"
        "[代&#8288;码](https://github.com/acme/project) |"
    ) in readme
    assert (
        "| 2027-01-03 | A paper | Ada Lovelace | "
        "[论&#8288;文](https://arxiv.org/abs/2501.00003) |"
    ) in readme
    assert (
        "[A \\| B \\*test\\* &amp; More](https://arxiv.org/abs/2501.00004)"
        not in readme
    )
    assert "[代&#8288;码](https://github.com/acme/project)" in readme
    assert "2027-01-04" in readme
    assert "2027-01-03" in readme
    assert "| 2027-01-02 |" not in readme
    assert readme.count("| 2027-01-") == 2
    assert "2027-01-02 03:00 CST" in readme
    assert "[查看全部](https://example.test/arxiv-daily/?topic=slam)" in readme
    assert "**简体中文** | [English](README.en.md)" in readme
    assert "**数据更新：**" in readme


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


def test_english_readme_links_to_english_docs(tmp_path: Path) -> None:
    settings = make_settings(tmp_path, readme_limit=1)
    topics = [Topic(id="slam", name="SLAM", name_zh="同时定位与建图", any=["SLAM"])]
    papers = [
        make_paper(
            "2501.00001",
            topics=["slam"],
            title="A paper",
            authors=["A", "B", "C", "D"],
            code_url="https://github.com/acme/project",
        )
    ]
    store = make_store(papers, topics, "2027-01-01T00:00:00Z")
    readme = render_readme(settings, topics, store, "en")

    assert "[简体中文](README.md) | **English**" in readme
    assert "**Data updated:**" in readme
    assert "[Browse all 1 papers](https://example.test/arxiv-daily/?lang=en)" in readme
    assert "## SLAM" in readme
    assert "A, B, C et al." in readme
    assert "| Published | Title | Authors | Links |" in readme
    assert (
        "| 2027-01-01 | A paper | A, B, C et al. | "
        "[Paper](https://arxiv.org/abs/2501.00001)<br>"
        "[Code](https://github.com/acme/project) |"
    ) in readme
    assert "[A paper](https://arxiv.org/abs/2501.00001)" not in readme
    assert "[Code](https://github.com/acme/project)" in readme
    assert "[View all](https://example.test/arxiv-daily/?topic=slam&lang=en)" in readme
    assert "[Usage](USAGE.en.md)" in readme
    assert "[Setup guide](SETUP.en.md)" in readme
    assert "[Fork and deployment setup guide](SETUP.en.md)" in readme
    assert "[使用说明](USAGE.md)" not in readme


def test_chinese_readme_links_to_setup_guide(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    topics = [Topic(id="slam", name="SLAM", any=["SLAM"])]
    store = make_store([], topics, None)
    readme = render_readme(settings, topics, store)

    assert "[配置指南](SETUP.md)" in readme
    assert "[Fork 与部署配置指南](SETUP.md)" in readme
    assert "[Setup guide](SETUP.en.md)" not in readme


def test_chinese_readme_uses_configured_topic_name(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    topics = [Topic(id="slam", name="SLAM", name_zh="同时定位与建图", any=["SLAM"])]
    store = make_store([], topics, None)
    readme = render_readme(settings, topics, store)
    assert "## 同时定位与建图（SLAM）" in readme


def test_readme_handles_no_topics_and_no_papers(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    disabled = [Topic(id="old", name="Old", enabled=False, any=["old"])]
    store = make_store([], disabled, None)
    readme = render_readme(settings, disabled, store)
    assert "没有启用主题" in readme
    assert "尚未收录" in readme

    active = [Topic(id="slam", name="SLAM", any=["SLAM"])]
    store = make_store([], active, None)
    readme = render_readme(settings, active, store)
    assert "## SLAM" in readme
    assert "该主题尚未收录论文。" in readme
