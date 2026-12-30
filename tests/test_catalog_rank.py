"""Validate the shipped commands, all catalog rows, reruns and allocation."""

import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data/processed/leetcode_master.jsonl"
pytestmark = pytest.mark.skipif(not MASTER.exists(), reason="Requires the user's offline catalog")


def execute(pool, out, *extra):
    script = ROOT / f"skills/{pool}-rank/scripts/rank.py"
    return subprocess.check_output([sys.executable, script, "--out", out, *extra], text=True)


def read_csv(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def test_default_commands(tmp_path):
    original = hashlib.sha256(MASTER.read_bytes()).hexdigest()
    ids = {json.loads(s)["id"] for s in MASTER.read_text().splitlines()}
    assert len(ids) == 4143
    assert "Built 4143" in execute("fintech", tmp_path)
    cache = tmp_path / "assessments.jsonl"
    stamp = cache.stat().st_mtime_ns
    shared = [json.loads(s) for s in cache.read_text().splitlines()]
    assert len(shared) == len(ids) and {j["id"] for j in shared} == ids
    assert sum(j["status"] == "reviewed" for j in shared) == 121
    assert all(not j["skills"] for j in shared if j["status"] == "provisional")
    files = {f: f.read_bytes() for f in tmp_path.iterdir()}
    assert "Reused 4143" in execute("quant", tmp_path)
    assert all(f.read_bytes() == before for f, before in files.items())
    for pool in ("fintech", "quant"):
        ranking = read_csv(tmp_path / (pool + ".csv"))
        by_id = {r["id"]: r for r in ranking}
        assert set(by_id) == ids and len(ranking) == len(ids)
        assert [int(r["rank"]) for r in ranking] == list(range(1, 4144))
        scores = [float(r["score"]) for r in ranking]
        assert sorted(scores, reverse=True) == scores
        plan = json.loads((tmp_path / (pool + "_practice.json")).read_text())
        for r in ranking:
            assert (r["status"] == "provisional") == (r["confidence"] == "low")
            d = sum(float(r[p]) * w for p, w in plan["mix"].items()) / 100
            assert abs(d - float(r["direct"])) < 1e-6
            assert (
                abs(
                    float(r["score"])
                    - (50 * d + 30 * float(r["foundations"]) + 20 * float(r["learning"])) / 4
                )
                < 0.0001
            )
        picked = [x["id"] for x in plan["trace"]]
        page = (tmp_path / f"{pool}.md").read_text()
        practice, top = page.split("## Top 50")
        for section, expected in ((practice, picked), (top, [r["id"] for r in ranking[:50]])):
            links = [line.split("](")[1].split(")")[0] for line in section.splitlines()
                     if line.startswith("| ") and "](" in line]
            assert links == [by_id[key]["url"] for key in expected]
        assert len(picked) == len(set(picked)) == 25
        assert all(by_id[k]["status"] == "reviewed" for k in picked)
        assert not plan["coverage"]["25"]["unmet"]
        for goal, minimum in plan["goals"].items():
            family, name = goal.split(".")
            if family == "skills":
                count = sum(name in by_id[k]["skills"].split() for k in picked)
            elif family == "difficulty":
                count = sum(by_id[k]["difficulty"] == name for k in picked)
            else:
                count = sum(
                    int(by_id[k][name]) >= 3
                    and all(int(by_id[k][name]) > int(by_id[k][p]) for p in plan["mix"] if p != name)
                    for k in picked
                )
            assert count >= minimum and count == plan["coverage"]["25"]["counts"][goal]
    queue = read_csv(tmp_path / "review_queue.csv")
    assert {x["id"] for x in queue} == {j["id"] for j in shared if j["status"] == "provisional"}
    assert "Reused 4143" in execute(
        "fintech", tmp_path, "--mix", "fraud=75,underwriting=15,monitoring=10"
    )
    assert cache.stat().st_mtime_ns == stamp
    assert (tmp_path / "fintech.csv").read_bytes() != files[tmp_path / "fintech.csv"]
    assert (tmp_path / "quant.csv").read_bytes() == files[tmp_path / "quant.csv"]
    cfg = json.loads((ROOT / "skills/quant-rank/references/profiles.json").read_text())
    cfg["weights"] = {"direct": 100, "foundations": 0, "learning": 0}
    cfg["catalog_practice"]["skills"]["sql"] = 30
    path = tmp_path / "custom.json"
    path.write_text(json.dumps(cfg))
    assert "Reused 4143" in execute("quant", tmp_path, "--config", path, "--view", "investment")
    assert cache.stat().st_mtime_ns == stamp
    assert all(
        float(r["score"]) == pytest.approx(25 * float(r["investment"]))
        for r in read_csv(tmp_path / "quant.csv")
    )
    result = json.loads((tmp_path / "quant_practice.json").read_text())
    assert result["coverage"]["25"]["unmet"]["skills.sql"] >= 5
    assert hashlib.sha256(MASTER.read_bytes()).hexdigest() == original
