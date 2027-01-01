from pathlib import Path

from arxiv_daily.cli import main
from arxiv_daily.config import load_settings
from arxiv_daily.topics import load_topics


def write_project(tmp_path: Path) -> Path:
    (tmp_path / "config.yaml").write_text(
        """
site:
  title: Test Daily
  description: Test digest
  description_zh: 测试摘要
  url: https://example.test/test/
  repository: https://github.com/example/test
  timezone: Asia/Shanghai
  readme_limit: 5
fetch:
  lookback_days: 3
  bootstrap_days: 30
  max_results_per_topic: 50
  bootstrap_max_results_per_topic: 10
  delay_seconds: 0
  retries: 1
paths:
  topics: topics.yaml
  data: docs/data/papers.json
  readme: README.md
""",
        encoding="utf-8",
    )
    (tmp_path / "topics.yaml").write_text(
        """
topics:
  - id: one
    name: One
    any: [Alpha]
""",
        encoding="utf-8",
    )
    return tmp_path / "config.yaml"


def test_topics_cli_adds_and_disables(tmp_path: Path, capsys) -> None:
    config = write_project(tmp_path)
    assert main(
        [
            "--config",
            str(config),
            "topics",
            "add",
            "--id",
            "two",
            "--name",
            "Two",
            "--name-zh",
            "第二",
            "--any",
            "Beta",
        ]
    ) == 0
    topics = load_topics(load_settings(config).topics_path)
    assert [topic.id for topic in topics] == ["one", "two"]
    assert topics[1].enabled is True
    assert topics[1].name_zh == "第二"

    assert main(["--config", str(config), "topics", "disable", "two"]) == 0
    topics = load_topics(load_settings(config).topics_path)
    assert topics[1].enabled is False
    assert "Disabled topic 'two'" in capsys.readouterr().out


def test_build_creates_empty_data_and_readme(tmp_path: Path, capsys) -> None:
    config = write_project(tmp_path)
    assert main(["--config", str(config), "build"]) == 0
    settings = load_settings(config)
    assert settings.data_path.is_file()
    assert settings.readme_path.is_file()
    english_readme = settings.readme_path.with_name("README.en.md")
    assert english_readme.is_file()
    assert "# Test Daily" in settings.readme_path.read_text(encoding="utf-8")
    assert "该主题尚未收录论文。" in settings.readme_path.read_text(
        encoding="utf-8"
    )
    assert "No papers collected for this topic yet." in english_readme.read_text(
        encoding="utf-8"
    )
    assert "Rebuilt outputs" in capsys.readouterr().out
