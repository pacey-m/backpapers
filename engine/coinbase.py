"""Coinbase public market data: 1-minute candles for crypto pairs (free, no keys, no account).

Used only by intraday crypto strategies (rebalance "I", engine/intraday.py). Daily
crypto strategies use Yahoo closes (engine/data.py).

API
---
``GET {COINBASE_URL}/products/<PAIR>/candles?granularity=60&start=..&end=..`` returns
at most 300 candles, newest first, each ``[time, low, high, open, close, volume]``
where ``time`` is the bar START in Unix seconds (UTC) and ``start``/``end`` are
inclusive. Minutes without a trade are simply missing (engine/intraday.py fills
them). Public data allows about 10 requests a second per IP; this module stays
under config.COINBASE_REQUESTS_PER_SECOND.

Sessions
--------
On the crypto calendar every UTC day D is a session from 00:00 to 24:00 UTC
(1,440 minutes), so its bars END at 00:01 .. 24:00 (= 00:00 of D + 1). Crypto
prices need no split or dividend adjustment.

Cache (``data/cache/intraday/coinbase/<PAIR>/``, gitignored; market data is never committed)
---------------------------------------------------------------------------------------------
* ``<YYYY-MM>.parquet``: the 1-minute bars whose START falls in that month, indexed
  by bar END time (UTC, tz-naive), columns open, high, low, close, volume.
* ``state.json``: ``{"through": "<UTC time>"}``, the bar START up to which (exclusive)
  everything has been downloaded. It only moves forward after a month file is
  written, so an interrupted download resumes where it stopped and nothing is
  downloaded twice. The first download of one pair (from
  config.CRYPTO_INTRADAY_DATA_START) is about 16,000 requests, 30-40 minutes.
"""
from __future__ import annotations

import json
import logging
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config

log = logging.getLogger(__name__)

#: fetch(path, params) -> decoded JSON (a list of candles). Tests pass a fake.
Fetch = Callable[[str, dict], list]
CANDLES_PER_REQUEST = 300
FIELDS = ["open", "high", "low", "close", "volume"]


class CoinbaseError(RuntimeError):
    """Coinbase refused a request or returned something unusable (message says why)."""


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #
class _RateLimit:
    """At most ``per_second`` calls a second across threads."""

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


def http_fetch(retries: int = 6) -> Fetch:
    """A Fetch that calls Coinbase's public API (rate limited; retries 429, 5xx and network errors)."""
    limit = _RateLimit(config.COINBASE_REQUESTS_PER_SECOND)

    def fetch(path: str, params: dict) -> list:
        url = f"{config.COINBASE_URL}/{path}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={"User-Agent": "backpapers-engine", "Accept": "application/json"})
        last = ""
        for attempt in range(retries):
            limit.wait()
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8", "replace")[:300]
                if exc.code == 429 or exc.code >= 500:
                    last = f"HTTP {exc.code} {body}"
                    time.sleep(2 * (attempt + 1))
                    continue
                raise CoinbaseError(f"Coinbase {path} HTTP {exc.code}: {body}") from exc
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                last = str(exc)
                time.sleep(3 * (attempt + 1))
        raise CoinbaseError(f"Coinbase {path} failed after {retries} tries: {last}")
    return fetch


def _iso(ts: pd.Timestamp) -> str:
    return pd.Timestamp(ts).strftime("%Y-%m-%dT%H:%M:%SZ")


def candles_frame(rows: list) -> pd.DataFrame:
    """Coinbase candles -> DataFrame indexed by bar END time (UTC, tz-naive), sorted, no duplicates."""
    if not rows:
        return pd.DataFrame(columns=FIELDS, index=pd.DatetimeIndex([], name="time"), dtype=float)
    arr = np.asarray(rows, dtype=float)
    end = pd.to_datetime(arr[:, 0].astype("int64"), unit="s") + pd.Timedelta(minutes=1)
    df = pd.DataFrame({"open": arr[:, 3], "high": arr[:, 2], "low": arr[:, 1], "close": arr[:, 4],
                       "volume": arr[:, 5]}, index=pd.DatetimeIndex(end, name="time"))
    return df[~df.index.duplicated(keep="last")].sort_index()


def get_minutes(fetch: Fetch, pair: str, start: pd.Timestamp, stop: pd.Timestamp, workers: int = 4) -> pd.DataFrame:
    """All 1-minute bars of ``pair`` whose START is in [start, stop) (UTC, tz-naive), indexed by END time."""
    start, stop = pd.Timestamp(start), pd.Timestamp(stop)
    step = pd.Timedelta(minutes=CANDLES_PER_REQUEST)
    windows = []
    s = start
    while s < stop:
        e = min(s + step, stop) - pd.Timedelta(minutes=1)     # inclusive end
        windows.append((s, e))
        s += step
    if not windows:
        return candles_frame([])

    def one(w):
        return fetch(f"products/{pair}/candles", {"granularity": 60, "start": _iso(w[0]), "end": _iso(w[1])})

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        pages = list(pool.map(one, windows))
    rows = [c for page in pages if isinstance(page, list) for c in page]
    df = candles_frame(rows)
    begin = df.index - pd.Timedelta(minutes=1)
    return df[(begin >= start) & (begin < stop)]


# --------------------------------------------------------------------------- #
# sessions and cache
# --------------------------------------------------------------------------- #
def session_times(start, end) -> pd.DataFrame:
    """Crypto sessions (UTC days) with ``open`` (00:00), ``close`` (24:00) as UTC tz-naive and ``minutes``."""
    days = cal.sessions(start, end, cal.CRYPTO)
    out = pd.DataFrame(index=days)
    out["open"] = days
    out["close"] = days + pd.Timedelta(days=1)
    out["minutes"] = 1440
    return out


def _dir(pair: str) -> Path:
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in pair)
    return config.INTRADAY_CACHE_DIR / "coinbase" / safe


def _through(folder: Path) -> pd.Timestamp | None:
    p = folder / "state.json"
    return pd.Timestamp(json.loads(p.read_text(encoding="utf-8"))["through"]) if p.exists() else None


def _read_months(folder: Path, first: pd.Timestamp, stop: pd.Timestamp) -> pd.DataFrame:
    frames = [pd.read_parquet(p) for p in sorted(folder.glob("*.parquet"))
              if pd.Period(p.stem, "M").start_time < stop and pd.Period(p.stem, "M").end_time >= first]
    if not frames:
        return candles_frame([])
    df = pd.concat(frames)
    begin = df.index - pd.Timedelta(minutes=1)
    return df[(begin >= first) & (begin < stop)].sort_index()


def load_symbol(pair: str, end: pd.Timestamp, fetch: Fetch | None = None) -> pd.DataFrame:
    """1-minute bars of ``pair`` for every crypto session from CRYPTO_INTRADAY_DATA_START through ``end`` (a UTC day).

    Downloads only what the cache does not have yet (see module docstring);
    ``fetch`` defaults to :func:`http_fetch`. Raises CoinbaseError if nothing could be loaded.
    """
    first = pd.Timestamp(config.CRYPTO_INTRADAY_DATA_START)
    stop = pd.Timestamp(end).normalize() + pd.Timedelta(days=1)     # bar STARTs before 24:00 of `end`
    folder = _dir(pair)
    through = _through(folder)
    through = first if through is None else through
    if through < stop:
        fetch = fetch or http_fetch()
        folder.mkdir(parents=True, exist_ok=True)
        month = pd.Period(through, "M")
        while month.start_time < stop:
            lo = max(through, month.start_time)
            hi = min(stop, (month + 1).start_time)
            new = get_minutes(fetch, pair, lo, hi)
            path = folder / f"{month}.parquet"
            if path.exists():
                old = pd.read_parquet(path)
                new = pd.concat([old, new])
                new = new[~new.index.duplicated(keep="last")].sort_index()
            if len(new):
                new.to_parquet(path)
            through = hi
            (folder / "state.json").write_text(json.dumps({"through": f"{through:%Y-%m-%dT%H:%M}"}), encoding="utf-8")
            log.info("coinbase %s: downloaded through %s", pair, f"{through:%Y-%m-%d %H:%M}")
            month += 1
    out = _read_months(folder, first, stop)
    if out.empty:
        raise CoinbaseError(f"no Coinbase 1-minute data for {pair} (check the pair exists on Coinbase, "
                            f"e.g. BTC-USD)")
    return out


def prefetch(pairs: list[str], end: pd.Timestamp | None = None) -> list[str]:
    """Fill the cache for ``pairs`` through the last completed UTC day. Returns the pairs that failed."""
    end = cal.last_completed_session(calendar=cal.CRYPTO) if end is None else end
    failed = []
    fetch = http_fetch()
    for p in sorted(set(pairs)):
        try:
            load_symbol(p, end, fetch)
        except Exception as exc:
            log.warning("Coinbase download failed for %s: %s", p, exc)
            failed.append(p)
    return failed
