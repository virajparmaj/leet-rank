"""API.SH transport and retry policy."""

import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Callable

import httpx

ENDPOINT = "https://api.api.sh/leetcode/v1/problems"
PAGE_SIZE = 100
QUERY = {"limit": PAGE_SIZE, "order_by": "id"}
MAX_ATTEMPTS_PER_PAGE = 4
MAX_RETRY_WAIT = 60


class RetrievalError(Exception):
    """Retrieval stopped before a verified dataset could be published."""


def retry_delay(value: str | None, fallback: int) -> float:
    if value is None:
        return fallback
    try:
        seconds = int(value)
    except ValueError:
        try:
            when = parsedate_to_datetime(value)
            if when.tzinfo is None:
                when = when.replace(tzinfo=UTC)
            seconds = (when - datetime.now(UTC)).total_seconds()
        except (ValueError, TypeError, OverflowError):
            return fallback
    return max(fallback, seconds)


def fetch_page(
    client: httpx.Client,
    page: int,
    record_attempt: Callable[[], None],
    sleep: Callable[[float], None] = time.sleep,
) -> bytes:
    """Fetch a page, counting every attempt before sending it."""
    for attempt in range(MAX_ATTEMPTS_PER_PAGE):
        record_attempt()
        delay = 2**attempt
        try:
            response = client.get(ENDPOINT, params={**QUERY, "page": page})
        except httpx.TransportError as exc:
            reason = type(exc).__name__
        else:
            status = response.status_code
            if response.is_success:
                return response.content
            if status in (401, 403):
                raise RetrievalError(f"Authentication failed (HTTP {status}). Check APISH_KEY.")
            reason = f"HTTP {status}"
            if status not in (408, 429) and not 500 <= status < 600:
                raise RetrievalError(f"Page {page} failed ({reason}).")
            delay = retry_delay(response.headers.get("Retry-After"), delay)
        if attempt + 1 == MAX_ATTEMPTS_PER_PAGE:
            raise RetrievalError(f"Page {page} exhausted its retries ({reason}).")
        if delay > MAX_RETRY_WAIT:
            raise RetrievalError(f"Page {page} returned {reason}. Resume after {delay:.0f} seconds.")
        sleep(delay)
    raise AssertionError("Retry loop must return or raise.")
