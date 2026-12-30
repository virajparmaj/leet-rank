"""Check the statement boundary and the pilot's practice goals offline."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from rank import REF, load_rows, run, setup


def audit():
    with TemporaryDirectory() as d:
        out = Path(d)
        status = run(REF / "sample.jsonl", REF / "reviews.jsonl", out, setup(), batch=113)
        data = load_rows(REF / "sample.jsonl")
        rows = load_rows(out / "evaluations.jsonl")
        pending = load_rows(out / "next.jsonl")
        assert len(data) == 113 and len(rows) == 74 and len(pending) == 39
        assert set(rows).isdisjoint(pending) and rows.keys() | pending.keys() == data.keys()
        assert all(x["status"] == "needs statement" for x in pending.values())
        assert sum("support" in r["judgment"] for r in rows.values()) == 46
        assert sum("solution" in r["modes"] for r in rows.values()) == 3
        practice = json.loads((out / "practice.json").read_text())
        assert not practice["coverage"]["10"]["unmet"]
        assert set(rows) == {r["id"] for r in practice["trace"]}
        print(json.dumps(status))
        print(json.dumps(practice["coverage"]["10"]))


if __name__ == "__main__":
    audit()
