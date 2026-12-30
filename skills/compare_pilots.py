"""Compare the same reviewed tasks in both pools, with fixed denominators."""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SAMPLE = [
    "35",
    "53",
    "56",
    "121",
    "175",
    "178",
    "184",
    "185",
    "215",
    "239",
    "303",
    "398",
    "528",
    "643",
    "981",
    "1164",
    "1193",
    "1321",
    "1934",
    "2890",
]
MIXES = {
    "fintech": "fraud=75,underwriting=15,monitoring=10",
    "quant": "investment=75,portfolio=15,quant=10",
}


def subset(folder, name, tmp):
    path = Path(tmp) / (name + ".jsonl")
    records = (folder / path.name).read_text().splitlines()
    path.write_text("".join(s + "\n" for s in records if json.loads(s)["id"] in SAMPLE))
    return path


def compare(out):
    out.mkdir(parents=True, exist_ok=True)
    runs = {}
    for pool, mix in MIXES.items():
        home = ROOT / (pool + "-rank")
        fintech = pool == "fintech"
        folder = home / ("sample" if fintech else "references")
        data, reviews = ("metadata", "assessments") if fintech else ("sample", "reviews")
        with TemporaryDirectory() as tmp:
            args = [
                sys.executable,
                home / "scripts/rank.py",
                "--catalog" if fintech else "--data",
                subset(folder, data, tmp),
                "--assessments" if fintech else "--cards",
                subset(folder, reviews, tmp),
            ]
            for variant, options in (("default", []), ("custom", ["--mix", mix])):
                target = Path(tmp) / variant
                subprocess.run(
                    [*args, "--out", target, *options], check=True, stdout=subprocess.DEVNULL
                )
                if fintech:
                    plan = json.loads((target / "results.json").read_text())
                    ranks, rows = plan["rankings"], plan["evaluations"]
                else:
                    plan = json.loads((target / "practice.json").read_text())
                    ranks = json.loads((target / "rankings.json").read_text())
                    with (target / "evaluations.jsonl").open() as f:
                        rows = {r["id"]: r for r in map(json.loads, f)}
                assert set(ranks["overall"]) == set(SAMPLE)
                runs[pool + "_" + variant] = {
                    "rank": {k: n for n, k in enumerate(ranks["overall"], 1)},
                    "score": {k: r["scores"]["overall"] for k, r in rows.items()},
                    "practice": plan["trace"][:10],
                    "goals": plan["goals"],
                    "coverage": plan["coverage"]["10"],
                }
    (out / "comparison.json").write_text(json.dumps(runs, indent=2) + "\n")
    print("ID", *runs)
    for k in SAMPLE:
        print(k, *(f"{r['rank'][k]} ({r['score'][k]:.2f})" for r in runs.values()))
    for name, r in runs.items():
        print(name, *(x["id"] for x in r["practice"]), r["coverage"])
    return runs


if __name__ == "__main__":
    compare(Path("reports/pilots"))
