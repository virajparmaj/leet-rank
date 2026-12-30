"""Offline checks of the applied ML ranking and evidence boundaries."""

import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import rank

CONFIG, TAX, EVIDENCE = rank.settings()
META = rank.records(rank.SAMPLE / "metadata.jsonl")
NOTES = rank.records(rank.SAMPLE / "assessments.jsonl")
JUDGMENTS = rank.records(rank.SAMPLE / "preparation.jsonl")


def evaluate(key, review=None, meta=None, judgment=None):
    return rank.score(
        meta or META[key], review or NOTES[key], CONFIG, TAX, EVIDENCE, judgment or JUDGMENTS[key]
    )


@pytest.fixture(scope="module")
def sample():
    rows = {k: evaluate(k) for k in META}
    return rows, rank.plan(rows, CONFIG)


def test_snapshot(sample):
    rows, result = sample
    assert len(rows) == 112 and rows.keys() == NOTES.keys() == JUDGMENTS.keys()
    for k, r in rows.items():
        note = r["analysis"]
        assert rank.digest(META[k]) == note["input_hash"]
        assert note["statement_source"] == META[k]["url"]
        assert all(0 <= s <= 100 for s in r["scores"].values())
        if note["verification"]:
            path, func = note["verification"].split("#")
            assert func in (ROOT / path).read_text()
    assert not result["blocked"] and not result["coverage"]["10"]["unmet"]
    assert set(result["selections"]["200"]) == set(rows)
    assert result["coverage"]["200"]["shortfall"] == 88


@pytest.mark.parametrize(
    "better,worse",
    [
        ("217", "51"),
        ("185", "10"),
        ("1193", "2241"),
        ("183", "2043"),
        ("1934", "620"),
        ("347", "146"),
        ("933", "76"),
        ("721", "200"),
        ("560", "974"),
        ("981", "704"),
        ("2889", "2878"),
    ],
)
def test_contrasts(sample, better, worse):
    rows, _ = sample
    assert rows[better]["overall"] > rows[worse]["overall"]


def test_no_metadata_rewards():
    key = "51"
    baseline = evaluate(key)
    for data in (
        {"id": key},
        dict(
            META[key],
            title="Detect Credit Card Fraud",
            difficulty="Easy",
            acceptance_rate=99.9,
            premium=True,
            has_solution=False,
            has_video_solution=False,
            topics=["database"],
            companies=["Stripe"],
        ),
    ):
        assert evaluate(key, meta=data)["scores"] == baseline["scores"]


def test_level_one_is_pending(tmp_path):
    a = dict(NOTES["1"], level=1, interviews={}, domain="none", connection="UNRELATED")
    for f in [
        "operation",
        "statement_source",
        "simple",
        "constraint",
        "insight",
        "trap",
        "state",
        "time",
        "space",
        "verification",
        "finance",
        "follow_up",
    ]:
        a[f] = None
    path = tmp_path / "a.jsonl"
    path.write_text(json.dumps(a))
    result = rank.run(rank.SAMPLE / "metadata.jsonl", path, tmp_path)
    assert result["pending"][0]["status"] == "needs statement and method"
    assert not result["rankings"]["overall"] and not result["trace"]
    with pytest.raises(ValueError):
        evaluate("1", dict(a, insight="made up"))


def test_evidence_isolation():
    r = evaluate("1")
    without = evaluate(
        "1", dict(NOTES["1"], interviews={}, sources=[], level=2, verification=None, interview=0)
    )
    assert r["scores"] == without["scores"] and r["confidence"] != without["confidence"]
    for code in ("IN", "JUP", "SO", "OA", "DL", "PT"):
        with pytest.raises(ValueError):
            evaluate("1", dict(NOTES["1"], interviews={code: "concept"}))
    with pytest.raises(ValueError):
        evaluate("1", dict(NOTES["1"], interviews={"CH": "exact"}))
    assert all(not r["exact_ids"] for r in EVIDENCE.values())


def test_profiles_and_selection(sample):
    rows, result = sample
    assert rows["721"]["scores"]["fraud"] > rows["721"]["scores"]["underwriting"]
    assert rows["1045"]["scores"]["underwriting"] > rows["1045"]["scores"]["monitoring"]
    assert rows["601"]["scores"]["monitoring"] > rows["601"]["scores"]["fraud"]
    assert rows["176"]["cluster"] == rows["177"]["cluster"]
    assert rows["2881"]["overall"] == rows["2884"]["overall"]
    assert rows["239"]["cluster"] != rows["643"]["cluster"]
    order = result["selections"]["200"]
    assert len({rows[k]["cluster"] for k in order[:25]}) == 25
    for n, values in result["selections"].items():
        assert values == order[: int(n)]
    for k in order:
        assert all(order.index(p) < order.index(k) for p in NOTES[k]["prerequisites"])
    blocked = rank.plan({"185": deepcopy(rows["185"])}, CONFIG)
    assert blocked["blocked"] == {"185": ["175", "178"]}
    assert blocked["coverage"]["10"]["unmet"] == blocked["goals"]
    assert rank.plan(dict(reversed(list(deepcopy(rows).items()))), CONFIG) == result


def test_personalization(sample):
    rows, result = sample
    copy = deepcopy(rows)
    plan = rank.plan(
        copy,
        CONFIG,
        {"217": {"mastery": 1}, "1193": {"solved": True, "minutes": 90, "failed_attempts": 2}},
        "fraud",
    )
    assert "217" not in plan["selections"]["200"]
    assert plan["rankings"] == result["rankings"]
    assert 0 < copy["1193"]["mastery"] < 0.8
    assert plan["separate_drills"].keys() == {"fraud"}
    assert rank.mastery(NOTES["1"], {"solved": True}) == 0.8


def test_bad_ratings():
    for wrong in (5, -1, True, 3.5, None):
        with pytest.raises(ValueError):
            evaluate("1", judgment=dict(JUDGMENTS["1"], learning=wrong))


def test_resumption_and_content_changes(tmp_path):
    catalog, notes = tmp_path / "data.jsonl", tmp_path / "review.jsonl"
    catalog.write_text(json.dumps(META["1"]) + "\n" + json.dumps(META["3"]))
    notes.write_text(json.dumps(NOTES["1"]))
    first = rank.run(catalog, notes, tmp_path)
    assert first["pending"][0]["id"] == "3"
    cached = next((tmp_path / "cache").glob("*.json"))
    mtime = cached.stat().st_mtime_ns
    assert rank.run(catalog, notes, tmp_path) == first
    assert cached.stat().st_mtime_ns == mtime
    notes.write_text(json.dumps(dict(NOTES["1"], insight="changed")))
    assert rank.run(catalog, notes, tmp_path)["pending"][0]["status"] == "needs judgment"
    notes.write_text(json.dumps(NOTES["1"]) + "\n" + json.dumps(NOTES["3"]))
    assert not rank.run(catalog, notes, tmp_path)["pending"]
    catalog.write_text(json.dumps(dict(META["1"], statement="new")) + "\n" + json.dumps(META["3"]))
    assert rank.run(catalog, notes, tmp_path)["pending"][0]["status"] == "stale"
    config = tmp_path / "config.json"
    config.write_text(json.dumps(dict(CONFIG, version="next")))
    assert len(rank.run(catalog, notes, tmp_path, config)["pending"]) == 2
