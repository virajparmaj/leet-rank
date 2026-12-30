"""Offline semantic review queue, scoring and practice planning. Python 3.11+."""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
SAMPLE = HOME / "sample"
sys.path.insert(0, str(HOME.parent))
import preparation as prep

PROFILES = ("fraud", "underwriting", "monitoring")
CONNECTION = {
    "DIRECT": 4,
    "STRONG TRANSFER": 3,
    "PARTIAL TRANSFER": 2,
    "FOUNDATIONAL": 1,
    "SPECULATIVE": 0,
    "UNRELATED": 0,
}
MATCH = {"format": 0, "concept": 1, "similar": 2, "exact": 3}
FIELDS = [
    "id",
    "input_hash",
    "rubric_version",
    "level",
    "statement_source",
    "operation",
    "constraint",
    "primary",
    "secondary",
    "simple",
    "insight",
    "state",
    "trap",
    "time",
    "space",
    "verification",
    "channel",
    "domain",
    "connection",
    "finance",
    "follow_up",
    "sources",
    "interviews",
    "minutes",
    "prerequisites",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(obj):
    encoded = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode()).hexdigest()


def records(path):
    data = {}
    for line in Path(path).read_text().splitlines():
        if line.strip():
            row = json.loads(line)
            key = str(row["id"])
            require(key not in data, f"Duplicate ID {key} in {path}")
            data[key] = row
    return data


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n")
    temp.replace(path)


def settings(path=HOME / "config/rubric.json", mix=None):
    cfg = prep.configure(path, PROFILES, mix)
    with (HOME / "config/concepts.psv").open() as f:
        concepts = {c["id"]: c for c in csv.DictReader(f, delimiter="|")}
    sources = records(HOME / "references/evidence.jsonl")
    for c in concepts.values():
        require(set(c["context"].split()) <= sources.keys(), c["id"])
    return cfg, concepts, sources


def validate(a, cfg, concepts, sources):
    key = a["id"]
    require(
        set(a) - {"interview", "transfer", "foundation", "reasoning"} == set(FIELDS),
        f"{key} invalid fields {set(a) ^ set(FIELDS)}",
    )
    level = a["level"]
    require(type(level) is int and 1 <= level <= 4, key)
    require(a["rubric_version"] == cfg["version"], f"{key} needs new review")
    require(a["primary"] in concepts and set(a["secondary"]) <= concepts.keys(), key)
    require(a["primary"] not in a["secondary"] and len(a["secondary"]) == len(set(a["secondary"])), key)
    require(a["domain"] and a["channel"], key)
    require(a["connection"] in CONNECTION, key)
    for field in ("interview", "transfer", "foundation", "reasoning"):
        if field not in a:
            continue
        require(type(a[field]) is int and 0 <= a[field] <= 4, f"{key} {field}")
    require(type(a["minutes"]) is int and a["minutes"] > 0, key)
    require(isinstance(a["prerequisites"], list) and key not in a["prerequisites"], key)
    require(
        all(
            sources[s]["kind"] in {"technical", "practice", "archive", "job", "platform"}
            for s in a["sources"]
        ),
        f"{key} invalid contextual citation",
    )
    for code, match in a["interviews"].items():
        s = sources[code]
        require(
            s["kind"] in {"guide", "report", "account"}
            and s["profiles"]
            and s["country"] in {"US", "?"}
            and match in MATCH,
            f"{key} invalid interview",
        )
        if match == "exact":
            require(key in s["exact_ids"], f"{key} unsupported exact match")
    if level == 1:
        require(
            not any(
                a[f]
                for f in [
                    "statement_source",
                    "operation",
                    "constraint",
                    "simple",
                    "insight",
                    "state",
                    "trap",
                    "time",
                    "space",
                    "finance",
                    "verification",
                ]
            )
            and a["domain"] == "none"
            and not a["interviews"]
            and not a["prerequisites"],
            f"{key} metadata only",
        )
    else:
        require(all(a[f] for f in ("statement_source", "operation", "follow_up")), key)
        if a["domain"] != "none":
            require(a["finance"] and a["insight"], f"{key} incomplete transfer chain")
        else:
            require(not a["finance"] and a["connection"] in {"UNRELATED", "FOUNDATIONAL"}, key)
    if level < 3:
        require(a["verification"] is None, key)
    else:
        require(
            all(a[f] for f in ("constraint", "simple", "insight", "state", "trap", "verification")), key
        )
    if level == 4:
        require(any(m != "format" for m in a["interviews"].values()), key)


def cluster(a):
    if a["level"] == 1 or not all(a[f] for f in ("insight", "state", "constraint", "trap")):
        return "unresolved-" + a["id"]
    # Conservative equality on human-normalized descriptions, never topic similarity.
    fields = ["primary", "insight", "state", "simple", "time", "space", "trap", "constraint", "channel"]
    return digest([a[f] for f in fields])[:16]


def score(meta, a, cfg, concepts, sources, judgment):
    validate(a, cfg, concepts, sources)
    require(a["level"] >= 2 and a["insight"], "Statement and method required")
    require(
        judgment["id"] == a["id"] and judgment["review_hash"] == prep.review_hash(a),
        "Stale preparation judgment",
    )
    scores, tiers = prep.score(judgment, cfg)
    return {
        "id": a["id"],
        "metadata": meta,
        "analysis": a,
        "judgment": judgment,
        "scores": scores,
        "tiers": tiers,
        "overall": scores["overall"],
        "tier": tiers["overall"],
        "confidence": {
            "task": "statement",
            "method": "checked" if a["level"] >= 3 else "derived",
            "transfer": "expert judgment",
        },
        "cluster": cluster(a),
        "family": a["primary"],
        "requires": a["prerequisites"],
    }


mastery = prep.mastery


def plan(rows, cfg, history=None, view="overall"):
    history = history or {}
    for key, row in rows.items():
        row["mastery"] = mastery(row["analysis"], history.get(key, {}))
    complete = {k for k, h in history.items() if k not in rows and h.get("mastery", 0) >= 0.85}
    result = prep.allocate(rows.values(), cfg, view, complete)
    result["rankings"] = {
        v: [r["id"] for r in prep.ordered(rows.values(), v)] for v in ("overall", *PROFILES)
    }
    result["selections"] = {str(n): [s["id"] for s in result["trace"][:n]] for n in prep.SIZES}
    return result


def run(
    catalog,
    assessments,
    out,
    config=HOME / "config/rubric.json",
    history=None,
    role=None,
    mix=None,
    judgments=SAMPLE / "preparation.jsonl",
):
    cfg, concepts, sources = settings(config, mix)
    meta, reviews, ratings = records(catalog), records(assessments), records(judgments)
    require(reviews.keys() <= meta.keys(), "Assessment outside catalog")
    version = digest(
        [cfg, concepts, sources, Path(__file__).read_text(), Path(prep.__file__).read_text()]
    )
    rows, pending = {}, []
    for key, data in sorted(meta.items(), key=lambda pair: int(pair[0])):
        require(key.isdecimal(), f"Expected numeric problem ID, got {key}")
        a, j = reviews.get(key), ratings.get(key)
        input_hash = digest(data)
        if not a or a.get("input_hash") != input_hash or a.get("rubric_version") != cfg["version"]:
            pending.append(
                {
                    "id": key,
                    "input_hash": input_hash,
                    "rubric_version": cfg["version"],
                    "status": "stale" if a else "unreviewed",
                }
            )
            continue
        if a["level"] < 2 or not a["insight"] or not a["statement_source"]:
            pending.append(
                {
                    "id": key,
                    "input_hash": input_hash,
                    "rubric_version": cfg["version"],
                    "status": "needs statement and method",
                }
            )
            continue
        if not j or j.get("review_hash") != prep.review_hash(a):
            pending.append(
                {
                    "id": key,
                    "input_hash": input_hash,
                    "rubric_version": cfg["version"],
                    "review_hash": prep.review_hash(a),
                    "status": "needs judgment",
                }
            )
            continue
        path = out / "cache" / (digest([version, a, j]) + ".json")
        if path.exists():
            row = json.loads(path.read_text())
        else:
            row = score(data, a, cfg, concepts, sources, j)
            save(path, row)
        rows[key] = row
    result = plan(rows, cfg, history, role or "overall")
    result.update(
        version=version,
        rubric=cfg["scoring_version"],
        mix=cfg["mix"],
        weights=cfg["weights"],
        catalog_hash=digest(meta),
        assessments_hash=digest(reviews),
        history_hash=digest(history or {}),
        pending=pending,
        evaluations=rows,
    )
    save(out / "results.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=SAMPLE / "metadata.jsonl")
    parser.add_argument("--assessments", type=Path, default=SAMPLE / "assessments.jsonl")
    parser.add_argument("--config", type=Path, default=HOME / "config/rubric.json")
    parser.add_argument("--out", type=Path, default=Path("reports/pilots/fintech"))
    parser.add_argument("--history", type=Path, help="JSON object keyed by problem ID")
    parser.add_argument("--view", "--role", dest="view")
    parser.add_argument("--mix", help="fraud=70,underwriting=20,monitoring=10")
    parser.add_argument("--judgments", type=Path, default=SAMPLE / "preparation.jsonl")
    args = parser.parse_args()
    history = json.loads(args.history.read_text()) if args.history else {}
    result = run(
        args.catalog,
        args.assessments,
        args.out,
        args.config,
        history,
        args.view,
        args.mix,
        args.judgments,
    )
    print(
        f"{len(result['evaluations'])} scored, {len(result['pending'])} pending, "
        f"{len(result['blocked'])} blocked. {args.out / 'results.json'}"
    )
    for key in result["selections"]["25"][:10]:
        r = result["evaluations"][key]
        print(f"{key:>5} {r['scores'][result['view']]:6.2f} {r['metadata'].get('title', '')}")


if __name__ == "__main__":
    if "--pilot" in sys.argv:
        sys.argv.remove("--pilot")
    elif not any(
        arg.split("=")[0] in ("--catalog", "--assessments", "--judgments") for arg in sys.argv[1:]
    ):
        import rank_catalog

        rank_catalog.main("fintech")
        raise SystemExit

    main()
