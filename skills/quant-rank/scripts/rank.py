"""Local, deterministic scoring of reviewed quant-rank cards. No network access."""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references"
CONFIG = REF / "profiles.json"
sys.path.insert(0, str(ROOT.parent))
import preparation as prep

PROFILES = ("investment", "portfolio", "quant")
REVIEW = [
    "family",
    "cluster",
    "reasoning",
    "task",
    "baseline",
    "master",
    "invariant",
    "edge",
    "transfer",
    "application",
    "practical",
    "extension",
    "prerequisites",
    "limitation",
]


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def read_table(name, key):
    with (REF / name).open() as f:
        rows = list(csv.DictReader(f, delimiter="|"))
    result = {r[key]: r for r in rows}
    if len(result) != len(rows) or any(None in r or None in r.values() for r in rows):
        raise ValueError(name)
    return result


def setup(path=CONFIG, mix=None):
    cfg = prep.configure(path, PROFILES, mix)
    cfg["taxonomy"] = read_table("taxonomy.psv", "family")
    cfg["sources"] = read_table("evidence.psv", "id")
    cfg["engine"] = digest([Path(__file__).read_text(), Path(prep.__file__).read_text()])
    return cfg


def load_rows(path):
    with path.open() as f:
        rows = json.load(f) if path.suffix == ".json" else [json.loads(s) for s in f if s.strip()]
    by_id = {str(row["id"]): row for row in rows}
    if len(rows) != len(by_id):
        raise ValueError(f"Duplicate IDs in {path}")
    return by_id


def bind(record, cfg):
    return digest([cfg["version"], record])


def modes(record, card, cfg):
    modes = ["metadata"]
    if record.get("statement") and record.get("statement_ref"):
        modes.append("statement")
    if record.get("solution_verification"):
        if "statement" not in modes or not record.get("implementation"):
            raise ValueError("Solution verification needs statement and implementation")
        modes.append("solution")
    categories = {c: [] for c in "ABCDEF"}
    for link in card["evidence"]:
        cat, ref = link["category"], link["ref"]
        source = cfg["sources"][ref]
        work = source["stage"] == "work"
        if cat not in {"A", "B", "C", "D"} or work != (cat == "D") or not link["scope"].strip():
            raise ValueError(f"Check evidence {link}")
        if cat in "AB" and ("statement" not in modes or not link.get("match")):
            raise ValueError("Document operation and constraints for exact/equivalent claims")
        if cat in "ABC" and source["source"] in {"prep", "exercise"}:
            raise ValueError("Practice material alone cannot establish interview use")
        if link not in categories[cat]:
            categories[cat].append(link)
    if any(categories[c] for c in "ABC"):
        modes.append("interview")
    categories["E"] = ["semantic ratings and transfer judgments"]
    categories["F"] = [c for c in "ABCD" if not categories[c]]
    return modes, categories


def evaluate(record, card, cfg, judgment):
    if card["input_hash"] != bind(record, cfg) or card["id"] != str(record["id"]):
        raise ValueError(f"Stale review for {record['id']}")
    if any(not isinstance(card.get(k), str) or not card[k].strip() for k in REVIEW):
        raise ValueError(f"Incomplete review for {record['id']}")
    for k in ("alternative", "optimality"):
        if k not in card or (card[k] is not None and not str(card[k]).strip()):
            raise ValueError(f"Provide {k} or null")
    if judgment["id"] != card["id"] or judgment["review_hash"] != prep.review_hash(card):
        raise ValueError("Stale preparation judgment")
    support = judgment.get("support", {})
    if support and (support.get("statement_ref") != record.get("url") or not support.get("source")):
        raise ValueError("Check statement provenance")
    task = record
    if support:
        task = dict(record, statement=support["statement"], statement_ref=support["statement_ref"])
    modes_used, evidence = modes(task, card, cfg)
    if "statement" not in modes_used:
        raise ValueError("Statement required")
    if type(card["minutes"]) is not int or card["minutes"] < 1:
        raise ValueError("Expected a positive minute estimate")
    scores, tiers = prep.score(judgment, cfg)
    confidence = {
        "task": "local statement review" if support else "statement",
        "method": "checked" if "solution" in modes_used else "derived",
        "transfer": "expert judgment",
        "interview": next((c for c in "ABC" if evidence[c]), "F"),
        "application": "D" if evidence["D"] else "E",
    }
    return {
        "id": card["id"],
        "metadata": record,
        "analysis": card,
        "judgment": judgment,
        "version": cfg["scoring_version"],
        "modes": modes_used,
        "confidence": confidence,
        "concepts": cfg["taxonomy"][card["family"]]["concepts"],
        "evidence": evidence,
        "cluster": card["cluster"],
        "family": card["family"],
        "scores": scores,
        "tiers": tiers,
    }


def save(path, value):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(value)
    temp.replace(path)


def lines(rows):
    return "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)


def run(data, cards, out, cfg, view="overall", batch=20, judgments=REF / "preparation.jsonl"):
    ratings = load_rows(judgments)
    records, reviews = load_rows(data), load_rows(cards) if cards else {}
    if view not in {*PROFILES, "overall"} or batch < 1:
        raise ValueError("Check view or batch size")
    cache = out / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    fingerprint = digest(cfg)
    rows, pending, hits = [], [], 0
    for key, record in records.items():
        card = reviews.get(key)
        if not card or card.get("input_hash") != bind(record, cfg):
            pending.append({"id": key, "input_hash": bind(record, cfg), "record": record})
            continue
        j = ratings.get(key)
        current = j and j.get("review_hash") == prep.review_hash(card)
        support = j.get("support", {}) if current else {}
        if not (
            record.get("statement")
            and record.get("statement_ref")
            or support.get("statement")
            and support.get("statement_ref")
        ):
            pending.append(
                {
                    "id": key,
                    "input_hash": bind(record, cfg),
                    "record": record,
                    "status": "needs statement",
                }
            )
            continue
        if not current:
            pending.append(
                {
                    "id": key,
                    "input_hash": bind(record, cfg),
                    "record": record,
                    "review_hash": prep.review_hash(card),
                    "status": "needs judgment",
                }
            )
            continue
        path = cache / (digest([card, j, fingerprint]) + ".json")
        if path.exists():
            rows.append(json.loads(path.read_text()))
            hits += 1
        else:
            row = evaluate(record, card, cfg, j)
            save(path, json.dumps(row, sort_keys=True))
            rows.append(row)
    save(out / "next.jsonl", lines(pending[:batch]))
    save(out / "evaluations.jsonl", lines(rows))
    ranks = {v: [r["id"] for r in prep.ordered(rows, v)] for v in ("overall", *PROFILES)}
    save(out / "rankings.json", json.dumps(ranks, indent=2))
    plan = prep.allocate(rows, cfg, view)
    plan["sets"] = {n: plan["trace"][:n] for n in prep.SIZES if len(plan["trace"]) >= n}
    save(out / "practice.json", json.dumps(plan, indent=2))
    status = {
        "version": cfg["scoring_version"],
        "config_hash": fingerprint,
        "reviewed": len(rows),
        "mix": cfg["mix"],
        "weights": cfg["weights"],
        "pending": len(pending),
        "cache_hits": hits,
        "practice_sizes": list(plan["sets"]),
    }
    save(out / "status.json", json.dumps(status, indent=2))
    return status


if __name__ == "__main__":
    if "--pilot" in sys.argv:
        sys.argv.remove("--pilot")
    elif not any(arg.split("=")[0] in ("--data", "--cards", "--judgments") for arg in sys.argv[1:]):
        import rank_catalog

        rank_catalog.main("quant")
        raise SystemExit

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, help="Scoped input. Defaults to the reviewed pilot")
    p.add_argument("--cards", type=Path, help="Omit with --data to generate a review queue only")
    p.add_argument("--config", type=Path, default=CONFIG)
    p.add_argument("--out", default=Path("reports/pilots/quant"), type=Path)
    p.add_argument("--view", default="overall")
    p.add_argument("--mix", help="investment=70,portfolio=20,quant=10")
    p.add_argument("--judgments", type=Path, default=REF / "preparation.jsonl")
    p.add_argument("--batch", type=int, default=20)
    args = p.parse_args()
    if args.data is None:
        args.data = REF / "sample.jsonl"
        args.cards = args.cards or REF / "reviews.jsonl"
    print(
        json.dumps(
            run(
                args.data,
                args.cards,
                args.out,
                setup(args.config, args.mix),
                args.view,
                args.batch,
                args.judgments,
            )
        )
    )
