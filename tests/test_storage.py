import json
from pathlib import Path

import pytest

from arxiv_daily.storage import (
    StoreError,
    dump_store,
    empty_store,
    load_store,
    make_store,
    merge_papers,
    topic_catalog,
    write_if_changed,
)
from arxiv_daily.topics import Topic

from tests.helpers import make_paper


def test_missing_store_is_empty(tmp_path: Path) -> None:
    store = load_store(tmp_path / "missing.json")
    assert store == empty_store()
    assert "papers" in store and store["papers"] == []


def test_load_store_rejects_duplicate_ids(tmp_path: Path) -> None:
    path = tmp_path / "papers.json"
    path.write_text(
        json.dumps(
            {
                "meta": {"schema_version": 1, "updated_at": None, "topics": []},
                "papers": [make_paper("2501.00001").to_dict()] * 2,
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(StoreError, match="Duplicate paper id"):
        load_store(path)


def test_merge_adds_updates_and_unions_topics() -> None:
    existing = make_paper(
        "2501.00001",
        topics=["slam"],
        added_at="2027-01-01T00:00:00Z",
        title="Old title",
    )
    incoming = [
        make_paper(
            "2501.00001",
            topics=["sfm"],
            added_at="2027-01-03T00:00:00Z",
            title="New title",
        ),
        make_paper("2501.00002", topics=["sfm"], published="2027-01-02"),
        make_paper("2501.00002", topics=["slam"], published="2027-01-02"),
    ]
    merged, new_ids, updated_ids = merge_papers([existing], incoming)
    assert new_ids == ["2501.00002"]
    assert updated_ids == ["2501.00001"]
    by_id = {paper.id: paper for paper in merged}
    assert by_id["2501.00001"].topics == ["sfm", "slam"]
    assert by_id["2501.00001"].added_at == "2027-01-01T00:00:00Z"
    assert by_id["2501.00001"].title == "New title"
    assert by_id["2501.00002"].topics == ["sfm", "slam"]
    assert [paper.id for paper in merged] == ["2501.00002", "2501.00001"]


def test_merge_is_idempotent() -> None:
    paper = make_paper("2501.00001")
    merged, new_ids, updated_ids = merge_papers([paper], [paper])
    assert [item.id for item in merged] == ["2501.00001"]
    assert new_ids == []
    assert updated_ids == []


def test_make_store_and_catalog() -> None:
    topics = [
        Topic(id="slam", name="SLAM", name_zh="同时定位与建图", any=["SLAM"]),
        Topic(id="old", name="Old", enabled=False, any=["old"]),
    ]
    papers = [
        make_paper("2501.00001", topics=["slam"]),
        make_paper("2501.00002", topics=["legacy-topic"]),
    ]
    catalog = topic_catalog(topics, papers)
    assert catalog == [
        {
            "id": "slam",
            "name": "SLAM",
            "name_zh": "同时定位与建图",
            "enabled": True,
        },
        {"id": "old", "name": "Old", "enabled": False},
        {"id": "legacy-topic", "name": "legacy-topic", "enabled": False},
    ]
    store = make_store(papers, topics, "2027-01-02T00:00:00Z")
    assert store["meta"]["topics"] == catalog
    assert [paper["id"] for paper in store["papers"]] == ["2501.00002", "2501.00001"]
    assert json.loads(dump_store(store))["papers"] == store["papers"]


def test_write_if_changed_is_idempotent(tmp_path: Path) -> None:
    path = tmp_path / "docs" / "README.md"
    assert write_if_changed(path, "one\n") is True
    assert write_if_changed(path, "one\n") is False
    assert write_if_changed(path, "two\n") is True
    assert path.read_text(encoding="utf-8") == "two\n"
