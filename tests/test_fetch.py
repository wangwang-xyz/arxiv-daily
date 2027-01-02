from datetime import date, datetime, timezone

from arxiv_daily.fetch import (
    extract_code_url,
    fetch_topic,
    make_client,
    paper_from_result,
    strip_version,
)
from arxiv_daily.topics import Topic

from tests.helpers import make_settings


class FakeResult:
    def __init__(
        self,
        short_id: str,
        published: date,
        *,
        comment: str | None = None,
        summary: str = "An abstract.",
    ) -> None:
        self._short_id = short_id
        self.title = "A title"
        self.authors = ["Ada Lovelace", "Alan Turing"]
        self.summary = summary
        self.published = datetime(
            published.year, published.month, published.day, 12, tzinfo=timezone.utc
        )
        self.updated = self.published
        self.primary_category = "cs.CV"
        self.categories = ["cs.CV"]
        self.comment = comment

    def get_short_id(self) -> str:
        return self._short_id


def test_strip_version_and_extract_code_url() -> None:
    assert strip_version("2507.15716v2") == "2507.15716"
    assert strip_version("2507.15716") == "2507.15716"
    assert extract_code_url("Code: https://github.com/acme/project.") == (
        "https://github.com/acme/project"
    )
    assert extract_code_url("github.com/acme/project.git") == (
        "https://github.com/acme/project"
    )
    assert extract_code_url("No repository here", None) is None
    assert extract_code_url("https://gitlab.com/acme/project") is None


def test_client_uses_arxiv_safe_page_size(tmp_path) -> None:
    client = make_client(make_settings(tmp_path))
    assert client.page_size == 50


def test_paper_from_result_normalizes_fields() -> None:
    result = FakeResult(
        "2507.15716v2",
        date(2025, 7, 21),
        comment="Code: https://github.com/acme/project.",
        summary="A   short\n abstract.",
    )
    paper = paper_from_result(result, ["slam"], "2027-01-02T00:00:00Z")
    assert paper.id == "2507.15716"
    assert paper.title == "A title"
    assert paper.published == "2025-07-21"
    assert paper.summary == "A short abstract."
    assert paper.comment == "Code: https://github.com/acme/project."
    assert paper.code_url == "https://github.com/acme/project"
    assert paper.abs_url == "https://arxiv.org/abs/2507.15716"
    assert paper.pdf_url == "https://arxiv.org/pdf/2507.15716"
    assert paper.topics == ["slam"]


class FakeClient:
    def __init__(self, results: list[FakeResult]) -> None:
        self.results_list = results
        self.search = None

    def results(self, search):
        self.search = search
        return iter(self.results_list)


def test_fetch_topic_stops_at_cutoff() -> None:
    client = FakeClient(
        [
            FakeResult("2501.00003v1", date(2027, 1, 3)),
            FakeResult("2501.00002v1", date(2027, 1, 2)),
            FakeResult("2501.00001v1", date(2027, 1, 1)),
        ]
    )
    topic = Topic(id="vision", name="Vision", any=["vision"])
    papers = fetch_topic(
        client,
        topic,
        cutoff_date=date(2027, 1, 2),
        max_results=10,
        added_at="2027-01-04T00:00:00Z",
    )
    assert [paper.id for paper in papers] == ["2501.00003", "2501.00002"]
    assert client.search.query == '(all:"vision")'
    assert client.search.max_results == 10
