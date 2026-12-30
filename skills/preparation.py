"""Shared work-profile rubric and practice allocation for the two local pilots."""

import hashlib
import json
from collections import Counter
from pathlib import Path

DIMENSIONS = ("direct", "foundations", "learning")
SIZES = (10, 25, 50, 100, 200)


def review_hash(review):
    """Bind a judgment to its input and method, independently of optional citations."""
    fields = (
        "id",
        "input_hash",
        "operation",
        "constraint",
        "insight",
        "state",
        "task",
        "master",
        "invariant",
        "edge",
    )
    payload = {key: review[key] for key in fields if key in review}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def configure(path, profiles, mix=None):
    cfg = json.loads(Path(path).read_text())
    if mix is not None:
        pairs = [term.split("=") for term in mix.split(",")]
        if any(len(p) != 2 for p in pairs) or len({p[0] for p in pairs}) != len(pairs):
            raise ValueError("Use unique profile=percent pairs")
        cfg["mix"] = {key: int(value) for key, value in pairs}
    if set(cfg["profiles"]) != set(profiles):
        raise ValueError("Unexpected work profiles")
    for name, keys in (("weights", DIMENSIONS), ("mix", profiles)):
        values = cfg[name]
        if (
            set(values) != set(keys)
            or any(type(n) is not int or n < 0 for n in values.values())
            or sum(values.values()) != 100
        ):
            raise ValueError(
                f"{name} requires {keys} with nonnegative integer percentages totaling 100"
            )
    tiers = cfg["tiers"]
    if (
        set(tiers) != set("SABCDE")
        or tiers["E"] != 0
        or any(not 100 >= tiers[a] > tiers[b] for a, b in zip("SABCD", "ABCDE"))
    ):
        raise ValueError("Invalid tier boundaries")
    validate_goals(cfg["practice"], profiles)
    if "catalog_practice" in cfg:
        validate_goals({k: v for k, v in cfg["catalog_practice"].items() if k != "size"}, profiles)
    return cfg


def validate_goals(goals, profiles):
    if (
        set(goals) != {"skills", "profiles", "difficulty"}
        or set(goals["profiles"]) != set(profiles)
        or set(goals["difficulty"]) != {"Easy", "Medium", "Hard"}
        or any(type(n) is not int or n < 0 for group in goals.values() for n in group.values())
    ):
        raise ValueError("Check coverage groups and nonnegative integer targets")


def validate_judgment(judgment, profiles):
    direct = judgment["direct"]
    values = [*direct.values(), judgment["foundations"], judgment["learning"]]
    if (
        set(direct) != set(profiles)
        or any(type(n) is not int or n not in range(5) for n in values)
        or not judgment["why"].strip()
        or not isinstance(judgment["skills"], list)
        or not judgment["skills"]
        or any(not s.strip() for s in judgment["skills"])
    ):
        raise ValueError(f"Check preparation judgment for {judgment['id']}")


def score(judgment, cfg):
    validate_judgment(judgment, cfg["profiles"])
    return combine(judgment, cfg)


def combine(judgment, cfg):
    direct = judgment["direct"]
    weights = cfg["weights"]
    base = sum(weights[k] * judgment[k] for k in ("foundations", "learning"))
    scores = {p: round((base + weights["direct"] * d) / 4, 8) for p, d in direct.items()}
    scores["overall"] = round(sum(scores[p] * w for p, w in cfg["mix"].items()) / 100, 4)
    tiers = {p: max((v, t) for t, v in cfg["tiers"].items() if x >= v)[1] for p, x in scores.items()}
    return scores, tiers


def ordered(rows, view="overall"):
    return sorted(
        rows, key=lambda r: (-r["scores"][view], r["analysis"]["minutes"], int(r["id"]), r["id"])
    )


def membership(row):
    j = row["judgment"]
    labels = {f"skills.{s}" for s in j["skills"]}
    labels.add("difficulty." + row["metadata"].get("difficulty", "unknown"))
    best = max(j["direct"].values())
    winners = [p for p, value in j["direct"].items() if value == best]
    if best >= 3 and len(winners) == 1:
        labels.add("profiles." + winners[0])
    return labels


def allocate(rows, cfg, view="overall", completed=(), sizes=SIZES):
    """Greedy coverage first, then marginal value. Preserve intrinsic tie order."""
    if view not in {"overall", *cfg["profiles"]}:
        raise ValueError(f"Unknown profile {view}")
    active = [p for p, w in cfg["mix"].items() if w] if view == "overall" else [view]
    goals = {
        f"{group}.{k}": n
        for group, items in cfg["practice"].items()
        for k, n in items.items()
        if n and (group != "profiles" or k in active)
    }
    counts, clusters, families = Counter(), Counter(), Counter()
    complete = set(completed)
    pool, trace = {}, []
    for row in ordered(rows, view):
        if row.get("mastery", 0) >= 0.85:
            complete.add(row["id"])
            clusters[row["cluster"]] += 1
            families[row["family"]] += 1
        else:
            pool[row["id"]] = row
    labels = {k: membership(row) for k, row in pool.items()}

    def gain(row):
        value = row["scores"][view] * (1 - row.get("mastery", 0))
        return value / (1 + 0.25 * families[row["family"]] + 2 * clusters[row["cluster"]])

    while pool and len(trace) < max(sizes):
        needed = {k for k, n in goals.items() if counts[k] < n}
        ready = [k for k, r in pool.items() if complete.issuperset(r.get("requires", []))]
        if not ready:
            break
        # A lower-ranked prerequisite can enable a higher-value two-problem sequence.
        benefits = {k: gain(pool[k]) for k in ready}
        if len(trace) + 1 < max(sizes):
            for child in pool.values():
                missing = set(child.get("requires", [])) - complete
                if len(missing) == 1:
                    parent = next(iter(missing))
                    if parent in benefits:
                        benefits[parent] = max(benefits[parent], (gain(pool[parent]) + gain(child)) / 2)
        key = max(ready, key=lambda k: (len(needed & labels[k]), benefits[k]))
        r = pool.pop(key)
        trace.append(
            {
                "id": key,
                "gain": round(benefits[key], 4),
                "score": r["scores"][view],
                "covers": sorted(needed & labels[key]),
                "cluster": r["cluster"],
            }
        )
        complete.add(key)
        counts.update(labels[key])
        clusters[r["cluster"]] += 1
        families[r["family"]] += 1

    coverage = {}
    for n in sizes:
        prefix = trace[:n]
        actual = Counter(label for pick in prefix for label in labels[pick["id"]])
        coverage[str(n)] = {
            "selected": len(prefix),
            "shortfall": n - len(prefix),
            "counts": {k: actual[k] for k in goals},
            "unmet": {k: target - actual[k] for k, target in goals.items() if actual[k] < target},
        }
    return {
        "view": view,
        "goals": goals,
        "coverage": coverage,
        "trace": trace,
        "blocked": {
            k: sorted(set(r.get("requires", [])) - complete)
            for k, r in pool.items()
            if not complete.issuperset(r.get("requires", []))
        },
        "separate_drills": {p: cfg["profiles"][p]["drill"] for p in active},
    }


def mastery(a, entry):
    if "mastery" in entry:
        m = entry["mastery"]
        if type(m) not in (int, float) or not 0 <= m <= 1:
            raise ValueError("mastery must be 0..1")
        return m
    if not entry.get("solved"):
        return 0
    failed = entry.get("failed_attempts", 0)
    minutes = entry.get("minutes", a["minutes"])
    if type(failed) is not int or failed < 0 or minutes <= 0:
        raise ValueError("invalid history")
    return 0.8 * min(1, a["minutes"] / minutes) / (1 + 0.25 * failed)
