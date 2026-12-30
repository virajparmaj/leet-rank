"""Refresh both rankings from one offline assessment cache."""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import check_methods
import preparation as prep

ROOT = Path(__file__).resolve().parent
MASTER = ROOT.parent / "data/processed/leetcode_master.jsonl"
FIN = ROOT / "fintech-rank/sample"
QUANT = ROOT / "quant-rank/references"
CONFIG = {"fintech": FIN.parent / "config/rubric.json", "quant": QUANT / "profiles.json"}
PROFILES = {
    "fintech": ("fraud", "underwriting", "monitoring"),
    "quant": ("investment", "portfolio", "quant"),
}
ALL = (*PROFILES["fintech"], *PROFILES["quant"])
FIELDS = (*ALL, "foundations", "learning")
EXPECTED = 4143


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path):
    result = {}
    with path.open() as f:
        for line in f:
            row = json.loads(line)
            key = row["id"]
            require(key.isdecimal() and key not in result, f"Invalid or duplicate ID {key} in {path}")
            result[key] = row
    return result


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, text):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    tmp.replace(path)


def csv_file(path, records):
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    tmp.replace(path)


def reviewed(master):
    """Reconcile the overlapping review sets once, independently of profile weights."""
    notes = rows(FIN / "assessments.jsonl")
    cards = rows(QUANT / "reviews.jsonl")
    enriched = rows(QUANT / "sample.jsonl")
    combined = {}
    for pool, folder, reviews in (("fintech", FIN, notes), ("quant", QUANT, cards)):
        for key, j in rows(folder / "preparation.jsonl").items():
            a = reviews[key]
            require(j["review_hash"] == prep.review_hash(a), f"Stale {pool} judgment {key}")
            if pool == "fintech":
                raw = json.dumps(master[key], sort_keys=True, separators=(",", ":"))
                require(
                    a["level"] >= 2
                    and a["statement_source"] == master[key]["url"]
                    and a["operation"]
                    and a["insight"],
                    f"Missing statement or method {key}",
                )
            else:
                record = enriched[key]
                raw = json.dumps(["1.0.0", record], sort_keys=True)
                require(all(record[k] == v for k, v in master[key].items()), f"Catalog mismatch {key}")
                require(
                    (record.get("statement") and record.get("statement_ref")) or key in combined,
                    f"Missing statement {key}",
                )
                require(a["master"] and a["invariant"], f"Missing method {key}")
            require(
                hashlib.sha256(raw.encode()).hexdigest() == a["input_hash"], f"Stale {pool} input {key}"
            )
            prep.validate_judgment(j, PROFILES[pool])
            shared = {k: j[k] for k in ("skills", "foundations", "learning")}
            if key in combined:
                require(
                    all(combined[key][k] == v for k, v in shared.items()),
                    f"Conflicting assessments {key}",
                )
            else:
                combined[key] = dict(id=key, **shared, direct={}, why={}, status="reviewed")
            r = combined[key]
            r["direct"].update(j["direct"])
            r["why"][pool] = j["why"]
            checked = (
                a["level"] >= 3
                if pool == "fintech"
                else bool(enriched[key].get("solution_verification"))
            )
            if "source" not in r or checked:
                r.update(
                    operation=a.get("operation", a.get("task")),
                    method=a.get("insight", a.get("master")),
                    source=pool,
                    confidence="high" if checked else "medium",
                    minutes=a["minutes"],
                    family=a.get("primary", a.get("family")),
                )
            if pool == "fintech":
                r["requires"] = a["prerequisites"]
                fields = (
                    "primary",
                    "insight",
                    "state",
                    "simple",
                    "time",
                    "space",
                    "trap",
                    "constraint",
                    "channel",
                )
                r["cluster"] = hashlib.sha256(json.dumps([a[k] for k in fields]).encode()).hexdigest()[
                    :16
                ]
            else:
                r["cluster"] = a["cluster"]
    with (ROOT / "cross_pool.psv").open() as f:
        for row in csv.DictReader(f, delimiter="|"):
            r = combined[row["id"]]
            pool = row["pool"]
            require(pool not in r["why"] and row["why"], f"Duplicate or incomplete transfer {r['id']}")
            r["direct"].update({p: int(row[p]) for p in PROFILES[pool]})
            r["why"][pool] = row["why"]
    for r in combined.values():
        require(
            set(r["direct"]) == set(ALL) and all(v in range(5) for v in r["direct"].values()),
            f"Missing profile review {r['id']}",
        )
    for key in check_methods.verify():
        combined[key]["confidence"] = "high"
        combined[key]["verification"] = "skills/check_methods.py#" + key
    return combined


def build(master):
    """Use pilot group means as priors only. Never assign skills from catalog tags."""
    known = reviewed(master)
    groups = defaultdict(list)
    for key, r in known.items():
        for topic in set(master[key]["topics"]):
            groups[topic].append(
                {**r["direct"], "foundations": r["foundations"], "learning": r["learning"]}
            )
    # Five neutral pseudo-observations shrink small, purposively sampled groups.
    priors = {
        tag: {k: (10 + sum(x[k] for x in members)) / (5 + len(members)) for k in FIELDS}
        for tag, members in groups.items()
    }
    for key, meta in master.items():
        if key in known:
            yield known[key]
            continue
        tags = sorted(set(meta["topics"]) & priors.keys())
        values = {
            k: round(sum(priors[t][k] for t in tags) / len(tags), 6) if tags else 2 for k in FIELDS
        }
        yield {
            "id": key,
            "status": "provisional",
            "confidence": "low",
            "skills": [],
            "source": "metadata",
            "cohorts": {t: len(groups[t]) for t in tags},
            "direct": {p: values[p] for p in ALL},
            "foundations": values["foundations"],
            "learning": values["learning"],
        }


def assessments(master, out):
    sources = [
        MASTER,
        Path(__file__),
        Path(prep.__file__),
        Path(check_methods.__file__),
        ROOT / "cross_pool.psv",
        FIN / "assessments.jsonl",
        FIN / "preparation.jsonl",
        QUANT / "sample.jsonl",
        QUANT / "reviews.jsonl",
        QUANT / "preparation.jsonl",
    ]
    signature = {str(p.relative_to(ROOT.parent)): digest(p) for p in sources}
    cache = out / "assessments.jsonl"
    stamp = out / "cache.json"
    if cache.exists() and stamp.exists():
        previous = json.loads(stamp.read_text())
        if previous["sources"] == signature and previous["sha256"] == digest(cache):
            return rows(cache), True
    save(cache, "".join(json.dumps(r, sort_keys=True) + "\n" for r in build(master)))
    save(stamp, json.dumps({"sources": signature, "sha256": digest(cache)}, indent=2) + "\n")
    return rows(cache), False


def review_page(pool, ranking, plan):
    other = "quant" if pool == "fintech" else "fintech"
    mix = " · ".join(f"{key.title()} {value}%" for key, value in plan["mix"].items())
    lines = [
        f"# {pool.title()} Rank",
        "",
        f"[Practice order](#practice-order) · [Top 50](#top-50) · [{other.title()} Rank]({other}.md)",
        "",
        f"View **{plan['view']}** · {mix}",
        "",
        f"Full local list of {len(ranking):,} problems in `{pool}.csv`. "
        "Provisional scores are topic estimates. Practice uses reviewed problems only.",
        "",
        "## Practice order",
        "",
        "Follow this sequence for skill and difficulty coverage. Rank shows the overall position in this view.",
        "",
        "| Step | Rank | Problem | Difficulty | Skills |",
        "|---:|---:|---|---|---|",
    ]

    def link(row):
        title = row["title"].replace("|", "&#124;")
        return f"[{row['id']}. {title}]({row['url']})"

    for step, pick in enumerate(plan["trace"], 1):
        lines.append(
            f"| {step} | {pick['rank']} | {link(pick)} | {pick['difficulty']} | {pick['skills']} |"
        )
    lines.extend([
        "", "## Top 50", "",
        "| Rank | Problem | Difficulty | Score / 100 | Status |",
        "|---:|---|---|---:|---|",
    ])
    for row in ranking[:50]:
        lines.append(
            f"| {row['rank']} | {link(row)} | {row['difficulty']} | {row['score']} | {row['status']} |"
        )
    return "\n".join(lines) + "\n"


def rank_pool(pool, cfg, master, cache, out, view="overall", history=None):
    profiles = PROFILES[pool]
    require(view in ("overall", *profiles), f"Unknown view {view}")
    ranking, eligible = [], []
    history = history or {}
    for key, r in cache.items():
        meta = master[key]
        direct = {p: r["direct"][p] for p in profiles}
        j = {
            "id": key,
            "direct": direct,
            "foundations": r["foundations"],
            "learning": r["learning"],
            "skills": r["skills"],
            "why": r.get("why", {}).get(pool, "Metadata cohort prior only"),
        }
        scores, _ = prep.combine(j, cfg)
        d = (
            sum(direct[p] * cfg["mix"][p] for p in profiles) / 100
            if view == "overall"
            else direct[view]
        )
        ranking.append(
            dict(
                rank=0,
                id=key,
                title=meta["title"],
                difficulty=meta["difficulty"],
                score=scores[view],
                direct=round(d, 8),
                foundations=j["foundations"],
                learning=j["learning"],
                **direct,
                confidence=r["confidence"],
                status=r["status"],
                skills=" ".join(r["skills"]),
                basis=j["why"],
                url=meta["url"],
            )
        )
        if r["status"] == "reviewed":
            eligible.append(
                {
                    "id": key,
                    "judgment": j,
                    "scores": scores,
                    "metadata": meta,
                    "analysis": r,
                    "family": r["family"],
                    "cluster": r["cluster"],
                    "requires": r.get("requires", []),
                    "mastery": prep.mastery(r, history.get(key, {})),
                }
            )
    ranking.sort(key=lambda x: (-x["score"], cache[x["id"]].get("minutes", 100000), int(x["id"])))
    for i, row in enumerate(ranking, 1):
        row["rank"] = i
    path = out / (pool + ".csv")
    csv_file(path, ranking)
    with path.open() as f:
        exported = list(csv.DictReader(f))
    require(
        len(exported) == EXPECTED
        and {r["id"] for r in exported} == master.keys()
        and all(int(r["rank"]) == i for i, r in enumerate(exported, 1)),
        f"Invalid {pool} export",
    )
    goals = cfg["catalog_practice"]
    size = goals["size"]
    require(type(size) is int and 1 <= size <= 200, "Choose a catalog practice size from 1 to 200")
    plan = prep.allocate(
        eligible,
        dict(cfg, practice={k: goals[k] for k in ("skills", "profiles", "difficulty")}),
        view,
        sizes=(size,),
    )
    by_id = {r["id"]: r for r in ranking}
    for pick in plan["trace"]:
        item = by_id[pick["id"]]
        pick.update({k: item[k] for k in ("rank", "title", "skills", "difficulty", "basis", "url")})
    plan.update(weights=cfg["weights"], mix=cfg["mix"], size=size)
    save(out / (pool + "_practice.json"), json.dumps(plan, indent=2) + "\n")
    save(out / (pool + ".md"), review_page(pool, ranking, plan))
    return ranking, plan


def priorities(out, results, configs, cache):
    """Screen potential replacements without asserting the missing skills."""
    queue = {}
    for pool, (ranking, plan) in results.items():
        cfg = configs[pool]
        tail = min((x["gain"] for x in plan["trace"] if not x["covers"]), default=0)
        for r in ranking:
            if r["status"] != "provisional":
                continue
            # Sensitivity scenario: one more anchor of direct relevance and learning.
            upper = r["score"] + sum(
                cfg["weights"][k] * min(1, 4 - r[k]) / 4 for k in ("direct", "learning")
            )
            item = queue.setdefault(
                r["id"],
                {
                    "id": r["id"],
                    "title": r["title"],
                    "difficulty": r["difficulty"],
                    "url": r["url"],
                    "cohorts": " ".join(sorted(cache[r["id"]]["cohorts"])),
                    "priority": 0,
                },
            )
            item[pool + "_rank"] = r["rank"]
            item[pool + "_gain_margin"] = round(upper - tail, 4)
            item["priority"] = max(item["priority"], item[pool + "_gain_margin"])
    ordered = sorted(queue.values(), key=lambda r: (-r["priority"], int(r["id"])))
    # Break equal priority in favor of inspecting distinct cohort combinations.
    seen = set()
    for item in ordered:
        item["repeat_cohort"] = item["cohorts"] in seen
        seen.add(item["cohorts"])
    ordered.sort(key=lambda r: (-r["priority"], r["repeat_cohort"]))
    if ordered:
        csv_file(out / "review_queue.csv", ordered)


def run(out, configs, views=None, history=None):
    master = rows(MASTER)
    require(len(master) == EXPECTED, "Expected the verified 4,143-ID snapshot")
    out.mkdir(exist_ok=True, parents=True)
    cache, hit = assessments(master, out)
    require(cache.keys() == master.keys(), "Cache ID mismatch")
    results = {
        pool: rank_pool(pool, cfg, master, cache, out, (views or {}).get(pool, "overall"), history)
        for pool, cfg in configs.items()
    }
    priorities(out, results, configs, cache)
    reviewed_count = sum(r["status"] == "reviewed" for r in cache.values())
    report = {
        "catalog_sha256": digest(MASTER),
        "cache_sha256": digest(out / "assessments.jsonl"),
        "reviewed": reviewed_count,
        "provisional": len(master) - reviewed_count,
        "pools": {},
    }
    for pool, (ranking, plan) in results.items():
        report["pools"][pool] = {
            "rows": len(ranking),
            "unique_ids": len({r["id"] for r in ranking}),
            "exact_catalog_match": True,
            "view": plan["view"],
            "mix": plan["mix"],
            "weights": plan["weights"],
            "ranking_sha256": digest(out / (pool + ".csv")),
            "practice": plan["coverage"],
        }
    save(out / "validation.json", json.dumps(report, indent=2) + "\n")
    print("Reused" if hit else "Built", len(cache), "assessments.", reviewed_count, "reviewed.", out)
    for name, pool in report["pools"].items():
        print(name, pool["unique_ids"], "unique IDs.", pool["practice"])
    return report


def main(primary=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT.parent / "reports/catalog")
    p.add_argument("--history", type=Path)
    for pool, config in CONFIG.items():
        for opt in ("config", "mix", "view"):
            names = [f"--{pool}-{opt}"]
            if primary == pool:
                names.append("--" + opt)
                if opt == "view":
                    names.append("--role")
            p.add_argument(
                *names,
                default=config if opt == "config" else "overall" if opt == "view" else None,
            )
    args = vars(p.parse_args())
    configs = {
        pool: prep.configure(args[pool + "_config"], PROFILES[pool], args[pool + "_mix"])
        for pool in CONFIG
    }
    run(
        args["out"],
        configs,
        {pool: args[pool + "_view"] for pool in CONFIG},
        json.loads(args["history"].read_text()) if args["history"] else {},
    )


if __name__ == "__main__":
    main()
