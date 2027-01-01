from pathlib import Path

import pytest

from arxiv_daily.config import ConfigError
from arxiv_daily.topics import (
    Topic,
    add_topic,
    build_query,
    load_topics,
    rename_topic,
    save_topics,
    set_topic_enabled,
)


def write_topics(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "topics.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_load_topics_defaults_and_query(tmp_path: Path) -> None:
    path = write_topics(
        tmp_path,
        """
topics:
  - id: vision
    name: Vision
    name_zh: 视觉
    any:
      - Visual Odometry
      - SLAM
    all:
      - robot
    exclude:
      - surgical
    categories:
      - cs.RO
      - cs.CV
  - id: paused
    name: Paused
    name_zh: 暂停
    enabled: false
    any: [NeRF]
""",
    )
    topics = load_topics(path)
    assert [topic.id for topic in topics] == ["vision", "paused"]
    assert topics[0].name_zh == "视觉"
    assert topics[0].enabled is True
    assert topics[1].enabled is False
    assert build_query(topics[0]) == (
        '((all:"robot") AND (all:"Visual Odometry" OR all:"SLAM") '
        'AND (cat:cs.RO OR cat:cs.CV)) ANDNOT (all:"surgical")'
    )
    assert build_query(topics[1]) == '(all:"NeRF")'


def test_all_groups_are_loaded_anded_and_roundtripped(tmp_path: Path) -> None:
    path = write_topics(
        tmp_path,
        """
topics:
  - id: robot-rl
    name: Robot RL
    all_groups:
      - ["reinforcement learning", "RL"]
      - ["locomotion", "legged robot"]
    exclude:
      - RLHF
""",
    )
    topics = load_topics(path)
    assert topics[0].all_groups == [
        ["reinforcement learning", "RL"],
        ["locomotion", "legged robot"],
    ]
    assert build_query(topics[0]) == (
        '((all:"reinforcement learning" OR all:"RL") '
        'AND (all:"locomotion" OR all:"legged robot")) '
        'ANDNOT (all:"RLHF")'
    )

    save_topics(path, topics)
    reloaded = load_topics(path)
    assert reloaded[0].all_groups == topics[0].all_groups


def test_empty_all_group_is_rejected(tmp_path: Path) -> None:
    path = write_topics(
        tmp_path,
        """
topics:
  - id: broken
    name: Broken
    all_groups:
      - []
      - [RL]
""",
    )
    with pytest.raises(ConfigError, match="group #1 must not be empty"):
        load_topics(path)

    path = write_topics(
        tmp_path,
        """
topics:
  - id: broken
    name: Broken
    all_groups: ["RL"]
""",
    )
    with pytest.raises(ConfigError, match="group #1 must be a list"):
        load_topics(path)


def test_duplicate_ids_and_unknown_fields_are_rejected(tmp_path: Path) -> None:
    path = write_topics(
        tmp_path,
        """
topics:
  - {id: same, name: One, any: [x]}
  - {id: same, name: Two, any: [y]}
""",
    )
    with pytest.raises(ConfigError, match="Duplicate topic id"):
        load_topics(path)

    path = write_topics(
        tmp_path,
        """
topics:
  - {id: one, name: One, any: [x], typo: true}
""",
    )
    with pytest.raises(ConfigError, match="unsupported fields"):
        load_topics(path)


def test_empty_query_and_bad_id_are_rejected(tmp_path: Path) -> None:
    path = write_topics(
        tmp_path,
        """
topics:
  - {id: Bad_ID, name: Bad, any: [x]}
""",
    )
    with pytest.raises(ConfigError, match="Invalid topic id"):
        load_topics(path)

    path = write_topics(
        tmp_path,
        """
topics:
  - {id: empty, name: Empty, exclude: [x]}
""",
    )
    with pytest.raises(ConfigError, match="needs at least one"):
        load_topics(path)


def test_double_quotes_in_terms_are_rejected() -> None:
    with pytest.raises(ConfigError, match="double quotes"):
        build_query(Topic(id="bad", name="Bad", any=['Visual "Odometry"']))


def test_add_rename_toggle_and_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "topics.yaml"
    topics = [Topic(id="one", name="One", any=["Alpha"])]
    add_topic(
        topics,
        topic_id="two",
        name="Two",
        name_zh="第二",
        any_terms=["Beta"],
        enabled=False,
    )
    rename_topic(topics, "two", "Second", name_zh="第三")
    set_topic_enabled(topics, "two", True)
    save_topics(path, topics)
    loaded = load_topics(path)
    assert [topic.id for topic in loaded] == ["one", "two"]
    assert loaded[1].name == "Second"
    assert loaded[1].name_zh == "第三"
    assert loaded[1].enabled is True
    assert loaded[1].any == ["Beta"]


def test_add_duplicate_id_is_rejected() -> None:
    topics = [Topic(id="one", name="One", any=["Alpha"])]
    with pytest.raises(ConfigError, match="already exists"):
        add_topic(topics, topic_id="one", name="Again", any_terms=["Beta"])
