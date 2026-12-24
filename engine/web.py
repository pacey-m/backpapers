"""One HTTP GET for every data source: retries with growing pauses, rate limits, clear errors."""
from __future__ import annotations

import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from functools import lru_cache

#: Sent to every free source. Never anything personal (CLAUDE.md).
USER_AGENT = "backpapers-engine/1.0"
#: Python's own default. FRED leaves requests from clients it does not know without an answer
#: (browser-like names since 2026-12-18, the name above since 2026-12-24) but serves this one.
PYTHON_AGENT = f"Python-urllib/{urllib.request.__version__}"


class WebError(RuntimeError):
    """A download failed for good. ``status`` is the HTTP status (None for a network error)."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class RateLimit:
    """At most ``per_second`` calls a second, across threads."""

    def __init__(self, per_second: float) -> None:
        self.gap = 1.0 / per_second
        self.lock = threading.Lock()
        self.next = 0.0

    def wait(self) -> None:
        with self.lock:
            now = time.monotonic()
            delay = max(0.0, self.next - now)
            self.next = max(now, self.next) + self.gap
        if delay:
            time.sleep(delay)


@lru_cache(maxsize=1)
def _context() -> ssl.SSLContext:
    try:
        import certifi   # comes with yfinance; Wikipedia's certificate chain needs a current bundle
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:   # pragma: no cover
        return ssl.create_default_context()


def get(url: str, params: dict | None = None, headers: dict | None = None, limit: RateLimit | None = None,
        tries: int = 5, pause: float = 3.0, timeout: float = 60.0, busy: tuple[int, ...] = (429,)) -> bytes:
    """The body of ``url``. Retries network errors, 5xx and the ``busy`` statuses (waiting five
    times longer for those); any other HTTP error raises at once."""
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT} | (headers or {}))
    last, status = "", None
    for attempt in range(1, tries + 1):
        if limit is not None:
            limit.wait()
        wait = pause * attempt
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=_context()) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            status, last = exc.code, f"HTTP {exc.code} {exc.read().decode('utf-8', 'replace')[:300]}"
            if exc.code not in busy and exc.code < 500:
                raise WebError(f"{_short(url)}: {last}", status) from exc
            wait *= 5 if exc.code in busy else 1
        except (OSError, TimeoutError) as exc:      # URLError, ConnectionError and socket errors are OSErrors
            status, last = None, f"{type(exc).__name__}: {exc}"
        if attempt < tries:
            time.sleep(wait)
    raise WebError(f"{_short(url)} failed after {tries} tries: {last}", status)


def _short(url: str) -> str:
    return url.split("?", 1)[0]
