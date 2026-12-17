"""Validate raw pagination, problem metadata, and processed exports offline."""

import json
from collections import Counter
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit

from .client import PAGE_SIZE

MASTER = Path("data/processed/leetcode_master.json")
JSONL = MASTER.with_suffix(".jsonl")
RAW = Path("data/raw")
REPORT = Path("reports/retrieval_report.json")

DIFFICULTIES = ("Easy", "Medium", "Hard")
CATEGORY_EXAMPLES = {
    "algorithms": "two-sum",
    "database": "combine-two-tables",
    "shell": "valid-phone-numbers",
    "concurrency": "print-in-order",
    "javascript": "counter",
    "pandas": "reshape-data-concatenate",
}
REQUIRED_FIELDS = ("id", "slug", "title", "url")
KNOWN_FIELDS = REQUIRED_FIELDS + (
    "difficulty", "acceptance_rate", "premium", "topics", "has_solution", "has_video_solution",
)


class ValidationError(Exception):
    """A response or local export failed verification."""


def page_count(total: int) -> int:
    return (total + PAGE_SIZE - 1) // PAGE_SIZE


def problem_id(value: object) -> str | None:
    if isinstance(value, str) and value.strip():
        return value.strip()
    if type(value) is int and value > 0:
        return str(value)
    return None


def has_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def raw_page_path(directory: Path, number: int) -> Path:
    return directory / f"page-{number:04d}.json"


def read_page(path: Path, number: int, expected_total: int | None) -> tuple[int, list[dict]]:
    try:
        data = json.loads(path.read_bytes())
    except (ValueError, UnicodeError) as exc:
        raise ValidationError(f"Page {number} is not valid JSON.") from exc
    if not isinstance(data, dict):
        raise ValidationError(f"Page {number} must contain a JSON object.")
    total = data.get("total")
    if type(total) is not int or total < 1:
        raise ValidationError(f"Page {number} has no positive integer total.")
    if expected_total is not None and total != expected_total:
        raise ValidationError(f"Page {number} changed the total from {expected_total} to {total}.")
    if type(data.get("page")) is not int or data["page"] != number:
        raise ValidationError(f"Requested page {number} returned a different page number.")
    items = data.get("items")
    expected_count = min(PAGE_SIZE, total - (number - 1) * PAGE_SIZE)
    if (
        not isinstance(items, list)
        or type(data.get("count")) is not int
        or expected_count < 1
        or len(items) != data["count"]
        or len(items) != expected_count
    ):
        raise ValidationError(f"Page {number} has an invalid item count (expected {expected_count}).")
    if any(not isinstance(item, dict) for item in items):
        raise ValidationError(f"Page {number} contains a non-object problem.")
    return total, items


def collect_pages(
    directory: Path, download: Callable[[int, Path], None] | None = None,
) -> tuple[int, list[dict]]:
    """Read and validate pages in request order, optionally filling gaps."""
    total = None
    number = 1
    records = []
    seen_ids = set()
    seen_slugs = set()
    page_ids = set()
    while total is None or number <= page_count(total):
        path = raw_page_path(directory, number)
        if not path.exists() and download is not None:
            download(number, path)
        if not path.is_file():
            raise ValidationError(f"Missing raw page {number}.")
        total, items = read_page(path, number, total)
        ids = [problem_id(item.get("id")) for item in items]
        slugs = [item["slug"].strip() if has_text(item.get("slug")) else None for item in items]
        fingerprint = frozenset(ids)
        if None not in fingerprint and fingerprint in page_ids:
            raise ValidationError(f"Page {number} repeated an earlier page of IDs.")
        for label, values, seen in (("IDs", ids, seen_ids), ("slugs", slugs, seen_slugs)):
            duplicates = [value for value, count in Counter(values).items()
                          if value is not None and (count > 1 or value in seen)]
            if duplicates:
                raise ValidationError(f"Page {number} has duplicate {label}: {', '.join(duplicates[:5])}.")
            seen.update(value for value in values if value is not None)
        page_ids.add(fingerprint)
        records.extend(items)
        number += 1
    if len(list(directory.glob("page-*.json"))) != page_count(total):
        raise ValidationError("Raw directory contains unexpected page files.")
    return total, records


def valid_url(value: str) -> bool:
    try:
        url = urlsplit(value)
        return url.scheme in ("http", "https") and bool(url.hostname)
    except ValueError:
        return False


def validate_problems(records: list[dict], expected_total: int) -> dict:
    ids = Counter()
    slugs = Counter()
    missing = Counter({name: 0 for name in KNOWN_FIELDS})
    invalid = Counter()
    difficulty = Counter(dict.fromkeys(DIFFICULTIES, 0))
    topics = Counter()
    access = Counter({"free": 0, "premium": 0})
    for record in records:
        for name in KNOWN_FIELDS:
            value = record.get(name)
            if value is None or (isinstance(value, str) and not value.strip()):
                missing[name] += 1
        identifier = problem_id(record.get("id"))
        if identifier is not None:
            ids[identifier] += 1
        else:
            invalid["id"] += 1
        if has_text(record.get("slug")):
            slugs[record["slug"].strip()] += 1
        else:
            invalid["slug"] += 1
        if not has_text(record.get("title")):
            invalid["title"] += 1
        if not has_text(record.get("url")) or not valid_url(record["url"]):
            invalid["url"] += 1
        level = record.get("difficulty")
        if level in DIFFICULTIES:
            difficulty[level] += 1
        else:
            invalid["difficulty"] += 1
        rate = record.get("acceptance_rate")
        if rate is not None and (type(rate) not in (int, float) or not 0 <= rate <= 100):
            invalid["acceptance_rate"] += 1
        tags = record.get("topics")
        if isinstance(tags, list) and all(has_text(tag) for tag in tags):
            topics.update(set(tags))
        else:
            invalid["topics"] += 1
        premium = record.get("premium")
        if type(premium) is bool:
            access["premium" if premium else "free"] += 1
        else:
            invalid["premium"] += 1

    coverage = {category: slug in slugs for category, slug in CATEGORY_EXAMPLES.items()}
    duplicate_ids = sorted(key for key, count in ids.items() if count > 1)
    duplicate_slugs = sorted(key for key, count in slugs.items() if count > 1)
    checks = {
        "count_matches": len(records) == len(ids) == expected_total,
        "unique_ids": not duplicate_ids,
        "unique_slugs": not duplicate_slugs,
        "valid_fields": not invalid,
        "premium_and_free_represented": all(access.values()),
        "category_examples_present": all(coverage.values()),
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "unique_problem_count": len(ids),
        "difficulty_distribution": dict(difficulty),
        "topic_distribution": dict(sorted(topics.items())),
        "premium_free_distribution": dict(access),
        "missing_fields": dict(missing),
        "invalid_fields": dict(invalid),
        "duplicate_ids": duplicate_ids,
        "duplicate_slugs": duplicate_slugs,
        "category_examples": {
            category: {"slug": slug, "present": coverage[category]}
            for category, slug in CATEGORY_EXAMPLES.items()
        },
    }


def validate_existing() -> dict:
    report = json.loads(REPORT.read_bytes())
    snapshot = report["snapshot"]
    if not isinstance(snapshot, str) or len(snapshot) != 32 or any(
        char not in "0123456789abcdef" for char in snapshot
    ):
        raise ValidationError("Report has an invalid raw snapshot ID.")
    total, records = collect_pages(RAW / snapshot)
    if total != report["expected_count"]:
        raise ValidationError("Raw page total disagrees with the retrieval report.")
    expected = json.dumps(records, sort_keys=True)
    exports = {
        MASTER: json.loads(MASTER.read_bytes()),
        JSONL: [json.loads(line) for line in JSONL.read_bytes().splitlines()],
    }
    for path, data in exports.items():
        if json.dumps(data, sort_keys=True) != expected:
            raise ValidationError(f"{path} differs from the raw pages.")
    validation = validate_problems(records, total)
    validation["checks"].update(pagination_complete=True, exports_match_raw=True)
    return {
        **report,
        "expected_count": total,
        "actual_count": len(records),
        "expected_pages": page_count(total),
        "completed_pages": page_count(total),
        "validation": validation,
    }


def main() -> int:
    try:
        result = validate_existing()
    except (ValidationError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Validation failed: {exc}")
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["validation"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
