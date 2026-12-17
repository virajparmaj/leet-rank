"""Retrieve and publish a validated LeetCode catalog."""

import argparse
import fcntl
import json
import os
import sys
from contextlib import ExitStack
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

import httpx
from dotenv import load_dotenv

from .client import ENDPOINT, QUERY, RetrievalError, fetch_page
from .validate import (
    JSONL, MASTER, RAW, REPORT, ValidationError, collect_pages, page_count,
    validate_existing, validate_problems,
)

CHECKPOINT = RAW / ".checkpoint.json"
REQUEST_LIMIT = 50


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def write_bytes(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as temp:
        temp_path = Path(temp.name)
        try:
            temp.write(content)
            temp.close()
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)


def write_json(path: Path, data: object) -> None:
    write_bytes(path, (json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode())


def retrieve(
    *, refresh: bool = False, max_requests: int = REQUEST_LIMIT,
    transport: httpx.BaseTransport | None = None,
) -> dict:
    if not 1 <= max_requests <= REQUEST_LIMIT:
        raise ValueError(f"Request limit must be between 1 and {REQUEST_LIMIT}.")
    RAW.mkdir(parents=True, exist_ok=True)
    with (RAW / ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RetrievalError("A retrieval is already running.") from exc
        return retrieve_locked(refresh, max_requests, transport)


def retrieve_locked(
    refresh: bool, max_requests: int, transport: httpx.BaseTransport | None,
) -> dict:
    if not refresh and CHECKPOINT.exists():
        state = json.loads(CHECKPOINT.read_bytes())
    elif not refresh and REPORT.exists():
        return validate_existing()
    else:
        state = {"snapshot": uuid4().hex, "started_at": now(), "request_attempts": 0}
        write_json(CHECKPOINT, state)

    directory = RAW / state["snapshot"]
    attempts = 0

    def record_attempt() -> None:
        nonlocal attempts
        if attempts >= max_requests:
            raise RetrievalError(f"Reached the {max_requests}-request cap. Re-run the fetch to resume.")
        state["request_attempts"] += 1
        write_json(CHECKPOINT, state)
        attempts += 1

    with ExitStack() as stack:
        client = None

        def download(number: int, path: Path) -> None:
            nonlocal client
            if client is None:
                load_dotenv(Path(".env"), interpolate=False)
                key = os.environ.get("APISH_KEY", "").strip()
                if not key:
                    raise RetrievalError("Set APISH_KEY in the repository's local .env file.")
                client = stack.enter_context(httpx.Client(
                    headers={"x-api-key": key}, timeout=30, transport=transport,
                ))
            write_bytes(path, fetch_page(client, number, record_attempt))
            print(f"Saved raw page {number} ({attempts} requests this run).", file=sys.stderr, flush=True)

        try:
            total, records = collect_pages(directory, download)
        except (RetrievalError, ValidationError, OSError, KeyboardInterrupt):
            print(
                f"Checkpoint retained. Requests this run: {attempts}. "
                f"Snapshot attempts / estimated maximum credits: {state['request_attempts']}.",
                file=sys.stderr,
            )
            raise

    validation = validate_problems(records, total)
    validation["checks"]["pagination_complete"] = True
    report = {
        "snapshot": state["snapshot"],
        "retrieval_started_at": state["started_at"],
        "retrieved_at": now(),
        "source": ENDPOINT,
        "request_parameters": QUERY,
        "expected_count": total,
        "actual_count": len(records),
        "expected_pages": page_count(total),
        "completed_pages": page_count(total),
        "request_attempts": state["request_attempts"],
        "request_attempts_this_run": attempts,
        "estimated_credits_consumed": state["request_attempts"],
        "credit_estimate_basis": "Upper bound of one credit per attempt.",
        "validation": validation,
    }
    if not validation["passed"]:
        write_json(directory / "failed-validation.json", report)
        raise ValidationError(f"Problem validation failed. See {directory / 'failed-validation.json'}.")

    write_json(MASTER, records)
    jsonl = "".join(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n" for record in records)
    write_bytes(JSONL, jsonl.encode())
    write_json(REPORT, report)
    CHECKPOINT.unlink()
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Start a new snapshot from page 1.")
    parser.add_argument("--max-requests", type=int, choices=range(1, REQUEST_LIMIT + 1),
                        metavar="1-50", default=REQUEST_LIMIT, help="Request cap (default 50).")
    args = parser.parse_args()
    try:
        report = retrieve(refresh=args.refresh, max_requests=args.max_requests)
    except (RetrievalError, ValidationError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Fetch failed: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrupted. Re-run the fetch to resume.", file=sys.stderr)
        return 130
    print(json.dumps(report, indent=2))
    return 0 if report["validation"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
