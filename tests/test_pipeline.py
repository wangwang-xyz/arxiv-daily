from datetime import date, datetime, timezone

import pytest

from arxiv_daily.pipeline import UpdateError, run_update
from arxiv_daily.storage import empty_store, make_store
from arxiv_daily.topics import Topic

from tests.helpers import make_paper, make_settings


def test_run_update_bootstraps_and_sets_timestamp(tmp_path, monkeypatch) -> None:
    settings = make_settings(tmp_path)
    topics = [Topic(id="slam", name="SLAM", any=["SLAM"])]
    calls = []

    def fake_fetch(client, topic, *, cutoff_date, max_results, added_at):
        calls.append((topic.id, cutoff_date, max_results, added_at))
        return [make_paper("2501.00001", topics=[topic.id], added_at=added_at)]

    monkeypatch.setattr("arxiv_daily.pipeline.fetch_topic", fake_fetch)
    now = datetime(2027, 1, 2, 0, 0, tzinfo=timezone.utc)
    store, result = run_update(
        settings, topics, empty_store(), now=now, client=object()
    )
    assert calls == [("slam", date(2026, 12, 3), 10, "2027-01-02T00:00:00Z")]
    assert result.new_ids == ["2501.00001"]
    assert result.updated_ids == []
    assert result.total == 1
    assert store["meta"]["updated_at"] == "2027-01-02T00:00:00Z"


def test_run_update_uses_lookback_and_keeps_timestamp_when_unchanged(
    tmp_path, monkeypatch
) -> None:
    settings = make_settings(tmp_path)
    topics = [Topic(id="slam", name="SLAM", any=["SLAM"])]
    existing_paper = make_paper(
        "2501.00001", topics=["slam"], added_at="2026-12-01T00:00:00Z"
    )
    store = make_store([existing_paper], topics, "2026-12-01T00:00:00Z")
    calls = []

    def fake_fetch(client, topic, *, cutoff_date, max_results, added_at):
        calls.append((cutoff_date, max_results))
        return [
            make_paper(
                "2501.00001",
                topics=["slam"],
                added_at=added_at,
                title=existing_paper.title,
            )
        ]

    monkeypatch.setattr("arxiv_daily.pipeline.fetch_topic", fake_fetch)
    now = datetime(2027, 1, 2, 0, 0, tzinfo=timezone.utc)
    new_store, result = run_update(
        settings, topics, store, now=now, client=object()
    )
    assert calls == [(date(2026, 12, 30), 50)]
    assert result.new_ids == []
    assert result.updated_ids == []
    assert new_store["meta"]["updated_at"] == "2026-12-01T00:00:00Z"


def test_run_update_since_overrides_cutoff(tmp_path, monkeypatch) -> None:
    settings = make_settings(tmp_path)
    topics = [Topic(id="slam", name="SLAM", any=["SLAM"])]
    calls = []

    def fake_fetch(client, topic, *, cutoff_date, max_results, added_at):
        calls.append((cutoff_date, max_results))
        return []

    monkeypatch.setattr("arxiv_daily.pipeline.fetch_topic", fake_fetch)
    run_update(
        settings,
        topics,
        empty_store(),
        since=date(2026, 1, 1),
        now=datetime(2027, 1, 2, tzinfo=timezone.utc),
        client=object(),
    )
    assert calls == [(date(2026, 1, 1), 50)]


def test_run_update_fails_without_partial_state(tmp_path, monkeypatch) -> None:
    settings = make_settings(tmp_path)
    topics = [
        Topic(id="slam", name="SLAM", any=["SLAM"]),
        Topic(id="sfm", name="SFM", any=["SFM"]),
    ]

    def fake_fetch(client, topic, **kwargs):
        if topic.id == "sfm":
            raise RuntimeError("provider failure")
        return [make_paper("2501.00001", topics=[topic.id])]

    monkeypatch.setattr("arxiv_daily.pipeline.fetch_topic", fake_fetch)
    with pytest.raises(UpdateError, match="no files were written"):
        run_update(
            settings,
            topics,
            empty_store(),
            now=datetime(2027, 1, 2, tzinfo=timezone.utc),
            client=object(),
        )


def test_run_update_rejects_disabled_or_unknown_selection(tmp_path) -> None:
    settings = make_settings(tmp_path)
    topics = [
        Topic(id="slam", name="SLAM", any=["SLAM"]),
        Topic(id="old", name="Old", enabled=False, any=["old"]),
    ]
    with pytest.raises(UpdateError, match="disabled"):
        run_update(
            settings,
            topics,
            empty_store(),
            selected_ids=["old"],
            client=object(),
        )
    with pytest.raises(UpdateError, match="Unknown topic"):
        run_update(
            settings,
            topics,
            empty_store(),
            selected_ids=["missing"],
            client=object(),
        )
