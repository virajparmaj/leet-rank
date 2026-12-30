"""Rebuild the local scorecard and check the pilot's practice goals."""

import argparse
import csv
import json
from pathlib import Path

from rank import PROFILES, SAMPLE, run


def diagnostics(out):
    result = run(SAMPLE / "metadata.jsonl", SAMPLE / "assessments.jsonl", out)
    rows = result["evaluations"]
    assert len(rows) == 112 and not result["pending"] and not result["blocked"]
    assert not result["coverage"]["10"]["unmet"]
    order = result["selections"]["200"]
    assert len(set(order)) == len(rows)
    with (out / "sample.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "rank",
                "id",
                "title",
                "difficulty",
                "method",
                "overall",
                *PROFILES,
                "foundations",
                "learning",
                "practice_order",
                "why",
            ]
        )
        for n, k in enumerate(result["rankings"]["overall"], 1):
            r = rows[k]
            j = r["judgment"]
            writer.writerow(
                [
                    n,
                    k,
                    r["metadata"]["title"],
                    r["metadata"]["difficulty"],
                    r["confidence"]["method"],
                    r["overall"],
                    *[r["scores"][p] for p in PROFILES],
                    j["foundations"],
                    j["learning"],
                    order.index(k) + 1,
                    j["why"],
                ]
            )
    return result["coverage"]["10"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("reports/pilots/fintech"))
    print(json.dumps(diagnostics(parser.parse_args().out)))
