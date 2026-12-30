"""Cross-pool regression checks, using only reviewed pilot IDs."""

import json

import pytest

from skills import compare_pilots
from skills import preparation as prep


def test_common_sample(tmp_path):
    runs = compare_pilots.compare(tmp_path)
    for run in runs.values():
        assert not run["coverage"]["unmet"] and not run["coverage"]["shortfall"]
        assert len({p["id"] for p in run["practice"]}) == 10
        assert all(run["coverage"]["counts"][g] >= v for g, v in run["goals"].items())
    f, q = runs["fintech_default"], runs["quant_default"]
    assert f["rank"]["1934"] < q["rank"]["1934"]
    assert f["rank"]["303"] > q["rank"]["303"]
    assert runs["fintech_custom"]["rank"]["239"] < f["rank"]["239"]
    assert runs["quant_custom"]["rank"]["184"] < q["rank"]["184"]
    assert any(f["rank"][p["id"]] > 10 and "skills.sampling" in p["covers"] for p in f["practice"])


@pytest.mark.parametrize(
    "path", ["fintech-rank/config/rubric.json", "quant-rank/references/profiles.json"]
)
def test_weights_and_planner_are_independent(path):
    path = compare_pilots.ROOT / path
    profiles = list(json.loads(path.read_text())["profiles"])
    cfg = prep.configure(path, profiles)
    first, second, third = profiles
    j = {
        "id": "0",
        "direct": {first: 4, second: 1, third: 0},
        "foundations": 2,
        "learning": 3,
        "why": "fixture",
        "skills": ["sql"],
    }
    scores, _ = prep.score(j, cfg)
    assert scores[first] == 80 and scores[second] == 42.5 and scores[third] == 30
    assert scores["overall"] == sum(scores[k] * w for k, w in cfg["mix"].items()) / 100
    single = prep.configure(path, profiles, f"{third}=0,{second}=0,{first}=100")
    assert prep.score(j, single)[0]["overall"] == scores[first]
    assert set(prep.allocate([], single)["separate_drills"]) == {first}
    cfg["practice"]["skills"]["sql"] = 100
    assert prep.score(j, cfg)[0] == scores
    for invalid in (
        "oops",
        f"{first}=100",
        f"{first}=90,{second}=10,{third}=1",
        f"{first}=101,{second}=-1,{third}=0",
        f"{first}=0,{first}=100",
    ):
        with pytest.raises(ValueError):
            prep.configure(path, profiles, invalid)
