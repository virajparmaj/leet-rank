import json
from pathlib import Path

import httpx
import pytest

from leet_rank.client import ENDPOINT, RetrievalError, fetch_page
from leet_rank.fetch import CHECKPOINT, retrieve
from leet_rank.validate import (
    CATEGORY_EXAMPLES, JSONL, MASTER, RAW, REPORT,
    ValidationError, validate_existing, validate_problems,
)


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APISH_KEY", "test-key")


def problems(total):
    examples = list(CATEGORY_EXAMPLES.values())
    return [
        {
            "id": str(i * 2 + 1),
            "slug": slug,
            "title": f"Problem {i} – example",
            "url": f"https://leetcode.com/problems/{slug}/",
            "difficulty": ("Easy", "Medium", "Hard")[i % 3],
            "acceptance_rate": 58.24,
            "premium": i % 2 == 0,
            "topics": ["database" if i == 1 else "example"],
            "has_solution": True,
            "has_video_solution": False,
            "provider_extra": {"flags": [i, None]},
        }
        for i in range(total)
        for slug in [examples[i] if i < len(examples) else f"example-{i}"]
    ]


def envelope(records, page):
    items = records[(page - 1) * 100:page * 100]
    return {
        "page": page, "count": len(items), "total": len(records), "items": items,
        "query": None, "difficulty": None, "tags": [], "future_field": 42,
    }


def serve(records, calls):
    def handler(request):
        page = int(request.url.params["page"])
        assert request.method == "GET"
        assert request.url.copy_with(query=None) == ENDPOINT
        assert dict(request.url.params) == {"page": str(page), "limit": "100", "order_by": "id"}
        assert request.headers["x-api-key"] == "test-key"
        calls.append(page)
        return httpx.Response(200, content=json.dumps(envelope(records, page)).encode())
    return httpx.MockTransport(handler)


def test_complete_retrieval_and_offline_validation():
    records = problems(4143)
    calls = []
    report = retrieve(transport=serve(records, calls))
    assert calls == list(range(1, 43))
    assert report["request_attempts"] == report["estimated_credits_consumed"] == 42
    assert report["expected_count"] == report["actual_count"] == 4143
    assert not CHECKPOINT.exists()

    snapshot = RAW / report["snapshot"]
    assert (snapshot / "page-0042.json").read_bytes() == json.dumps(envelope(records, 42)).encode()
    assert json.loads(MASTER.read_bytes()) == records
    assert [json.loads(line) for line in JSONL.read_bytes().splitlines()] == records
    result = validate_existing()["validation"]
    assert result["passed"] and result["checks"]["exports_match_raw"]
    assert result["topic_distribution"] == {"database": 1, "example": 4142}
    assert result["premium_free_distribution"] == {"free": 2071, "premium": 2072}

    assert retrieve(transport=serve(records, calls))["request_attempts"] == 42
    assert len(calls) == 42


def test_resume_keeps_raw_pages_and_cumulative_attempts():
    records = problems(205)
    calls = []
    with pytest.raises(RetrievalError, match="1-request cap"):
        retrieve(max_requests=1, transport=serve(records, calls))
    assert calls == [1]
    assert not MASTER.exists()
    assert len(list(RAW.glob("*/page-*.json"))) == 1
    report = retrieve(transport=serve(records, calls))
    assert calls == [1, 2, 3]
    assert report["request_attempts"] == 3
    assert report["request_attempts_this_run"] == 2
    assert validate_existing()["validation"]["passed"]


def test_refresh_preserves_previous_export_until_new_snapshot_passes():
    original = retrieve(transport=serve(problems(6), []))
    with pytest.raises(RetrievalError, match="1-request cap"):
        retrieve(refresh=True, max_requests=1, transport=serve(problems(101), []))
    assert json.loads(REPORT.read_bytes()) == original
    assert validate_existing()["actual_count"] == 6

    calls = []
    updated = retrieve(transport=serve(problems(101), calls))
    assert updated["actual_count"] == 101
    assert calls == [2]
    assert updated["snapshot"] != original["snapshot"]
    assert (RAW / original["snapshot"] / "page-0001.json").exists()


@pytest.mark.parametrize(
    ("issue", "message"),
    [
        ("total", "changed the total"),
        ("count", "invalid item count"),
        ("page", "different page number"),
        ("repeated", "repeated an earlier page"),
        ("id", "duplicate IDs"),
        ("slug", "duplicate slugs"),
        ("malformed", "not valid JSON"),
    ],
)
def test_bad_pagination_stops_without_fetching_later_pages(issue, message):
    records = problems(205)
    calls = []

    def reply(request):
        page = int(request.url.params["page"])
        calls.append(page)
        body = envelope(records, page)
        if page == 2:
            if issue == "malformed":
                return httpx.Response(200, content=b"not-json")
            if issue in ("total", "count", "page"):
                body[issue] += 1
            elif issue == "repeated":
                body["items"] = list(reversed(records[:100]))
            else:
                body["items"][0] = {**body["items"][0], issue: records[0][issue]}
        return httpx.Response(200, json=body)

    with pytest.raises(ValidationError, match=message):
        retrieve(transport=httpx.MockTransport(reply))
    assert calls == [1, 2]
    assert len(list(RAW.glob("*/page-*.json"))) == 2
    assert not MASTER.exists()


def test_existing_validation_detects_changes_to_topics_and_missing_pages():
    records = problems(101)
    report = retrieve(transport=serve(records, []))
    records[0]["topics"].clear()
    MASTER.write_text(json.dumps(records))
    with pytest.raises(ValidationError, match="differs from the raw pages"):
        validate_existing()

    (RAW / report["snapshot"] / "page-0002.json").unlink()
    with pytest.raises(ValidationError, match="Missing raw page 2"):
        validate_existing()


def test_metadata_validation_reports_issues():
    records = problems(6)
    records[0].update(id="", url="invalid", difficulty="Expert", acceptance_rate=101, topics=None)
    records[1].update(slug="two-sum", title="", premium=True)
    for record in records:
        record["premium"] = True
    result = validate_problems(records, 6)
    assert not result["passed"]
    assert result["duplicate_slugs"] == ["two-sum"]
    assert not result["category_examples"]["database"]["present"]
    assert not result["checks"]["premium_and_free_represented"]
    assert result["missing_fields"]["title"] == 1
    assert result["invalid_fields"] == dict.fromkeys(
        ("id", "url", "difficulty", "acceptance_rate", "topics", "title"), 1,
    )


@pytest.mark.parametrize("status", [401, 403])
def test_auth_failure_stops_immediately(status):
    calls = []

    def reply(request):
        calls.append(request)
        return httpx.Response(status)

    with pytest.raises(RetrievalError, match="Authentication failed"):
        retrieve(transport=httpx.MockTransport(reply))
    assert len(calls) == 1
    assert json.loads(CHECKPOINT.read_bytes())["request_attempts"] == 1


def test_key_from_dotenv(monkeypatch):
    monkeypatch.delenv("APISH_KEY")
    Path(".env").write_text("APISH_KEY=test-key\n")
    assert retrieve(transport=serve(problems(6), []))["actual_count"] == 6


def test_timeout_rate_limit_and_server_error_retry():
    outcomes = iter([None, 429, 503, 200])
    attempts, waits = [], []

    def reply(request):
        status = next(outcomes)
        if status is None:
            raise httpx.ReadTimeout("mock timeout", request=request)
        headers = {"Retry-After": "3"} if status == 429 else {}
        return httpx.Response(status, headers=headers, content=b"raw")

    with httpx.Client(transport=httpx.MockTransport(reply)) as client:
        assert fetch_page(client, 1, lambda: attempts.append(1), waits.append) == b"raw"
    assert len(attempts) == 4
    assert waits == [1, 3, 4]


def test_retries_are_bounded_and_count_against_run_cap(monkeypatch):
    import leet_rank.fetch as fetch_module

    def fast_fetch(client, page, record_attempt):
        return fetch_page(client, page, record_attempt, sleep=lambda _: None)

    monkeypatch.setattr(fetch_module, "fetch_page", fast_fetch)
    transport = lambda: httpx.MockTransport(lambda _: httpx.Response(503))
    with pytest.raises(RetrievalError, match="2-request cap"):
        retrieve(max_requests=2, transport=transport())
    assert json.loads(CHECKPOINT.read_bytes())["request_attempts"] == 2

    with pytest.raises(RetrievalError, match="exhausted its retries"):
        retrieve(transport=transport())
    assert json.loads(CHECKPOINT.read_bytes())["request_attempts"] == 6


def test_default_request_cap_is_hard():
    calls = []
    with pytest.raises(RetrievalError, match="50-request cap"):
        retrieve(transport=serve(problems(5001), calls))
    assert calls == list(range(1, 51))
    assert not REPORT.exists()
