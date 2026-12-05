"""Dukascopy's free historical data feed: 1-minute bid candles for currency pairs (no keys).

Used only by intraday forex strategies (rebalance "I", engine/intraday.py). Daily
forex strategies use the ECB reference rates (engine/forex.py).

Feed
----
``{DUKASCOPY_URL}/<EURUSD>/<YYYY>/<MM-1>/<DD>/BID_candles_min_1.bi5`` is one UTC day
of 1-minute candles (the month is counted from 00), LZMA-compressed records of 24
bytes, big-endian: seconds since 00:00 UTC (bar START), open, close, low, high
(integers: price x 1,000 for JPY-quoted pairs, x 100,000 for the others) and volume
(float, millions of units). Minutes without ticks are flat candles with zero volume;
they are dropped here (engine/intraday.py fills them). An empty file means no data.

Dukascopy throttles new connections (it answers 503 or drops them), but serves
requests on one open connection quickly. So requests go one at a time over a
kept-alive connection, retried with growing pauses. The first download of one
pair (about 2,800 day files from config.FOREX_INTRADAY_DATA_START) takes roughly
10-20 minutes; it is resumable.

Sessions
--------
A forex session D is the FX trading day from 17:00 New York time on the previous
calendar day to 17:00 on D (1,440 minutes; Monday's opens on Sunday at 17:00).
Times are New York clock time, tz-naive, like NYSE intraday data; daylight-saving
changes happen on Sundays at 02:00, when the market is closed, so no session spans
one. Prices are bids; the cost model (config.FOREX_COST_BPS) covers the spread.

Cache (``data/cache/intraday/dukascopy/<PAIR>/``, gitignored)
--------------------------------------------------------------
* ``<YYYY-MM>.parquet``: the minute bars whose UTC day falls in that month, indexed
  by bar END time (New York, tz-naive), columns open, high, low, close, volume.
* ``state.json``: ``{"through": "<YYYY-MM-DD>"}``: every UTC day before it has been
  downloaded. Only whole UTC days that ended over an hour ago are requested, and
  only sessions fully inside the downloaded days are returned, so a session is never
  half-filled.
"""
from __future__ import annotations

import http.client
import json
import logging
import lzma
import struct
import time
import urllib.parse
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config

log = logging.getLogger(__name__)

ET = "America/New_York"
FIELDS = ["open", "high", "low", "close", "volume"]
#: fetch(url) -> raw bytes (b"" when the day has no data). Tests pass a fake.
Fetch = Callable[[str], bytes]


class DukascopyError(RuntimeError):
    """Dukascopy data could not be loaded (message says why)."""


# --------------------------------------------------------------------------- #
# HTTP and parsing
# --------------------------------------------------------------------------- #
def http_fetch(retries: int = 8) -> Fetch:
    """A Fetch for the public feed: one kept-alive connection, retried with growing pauses.

    Dukascopy throttles new connections hard (often a minute each) but serves many
    requests on one open connection quickly, so the connection is reused and only
    reopened after an error.
    """
    host = urllib.parse.urlsplit(config.DUKASCOPY_URL).netloc
    state: dict = {"conn": None, "next": 0.0}

    def fetch(url: str) -> bytes:
        path = urllib.parse.urlsplit(url).path
        last = ""
        for attempt in range(retries):
            delay = state["next"] - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            state["next"] = time.monotonic() + config.DUKASCOPY_SECONDS_BETWEEN_REQUESTS
            try:
                if state["conn"] is None:
                    state["conn"] = http.client.HTTPSConnection(host, timeout=30)
                state["conn"].request("GET", path, headers={"User-Agent": "Mozilla/5.0 (backpapers-engine)",
                                                            "Connection": "keep-alive"})
                resp = state["conn"].getresponse()
                body = resp.read()
                if resp.status == 200:
                    return body
                if resp.status == 404:
                    return b""
                last = f"HTTP {resp.status}"
            except (OSError, http.client.HTTPException) as exc:
                last = f"{type(exc).__name__}: {exc}"
                if state["conn"] is not None:
                    state["conn"].close()
                state["conn"] = None
            time.sleep(min(60.0, 2.0 * 2 ** attempt))
        raise DukascopyError(f"Dukascopy request failed after {retries} tries ({last}): {url}")
    return fetch


def scale(pair: str) -> float:
    """Integer-to-price divisor: 1,000 for JPY-quoted pairs, 100,000 otherwise."""
    return 1e3 if pair.endswith("JPY") else 1e5


def day_url(pair: str, day: pd.Timestamp) -> str:
    """URL of one UTC day of 1-minute bid candles for ``pair`` ("EUR_USD")."""
    sym = pair.replace(config.FOREX_SEPARATOR, "")
    return f"{config.DUKASCOPY_URL}/{sym}/{day.year}/{day.month - 1:02d}/{day.day:02d}/BID_candles_min_1.bi5"


def parse_day(payload: bytes, pair: str, day: pd.Timestamp) -> pd.DataFrame:
    """One day file -> bars with volume indexed by END time (New York, tz-naive)."""
    if not payload:
        return empty()
    raw = lzma.decompress(payload)
    n = len(raw) // 24
    if not n:
        return empty()
    rec = np.array(struct.unpack(">" + "iiiiif" * n, raw[:n * 24]), dtype=float).reshape(n, 6)
    k = scale(pair)
    start = pd.Timestamp(day).tz_localize("UTC") + pd.to_timedelta(rec[:, 0], unit="s")
    end = (start + pd.Timedelta(minutes=1)).tz_convert(ET).tz_localize(None)
    df = pd.DataFrame({"open": rec[:, 1] / k, "high": rec[:, 4] / k, "low": rec[:, 3] / k,
                       "close": rec[:, 2] / k, "volume": rec[:, 5]}, index=pd.DatetimeIndex(end, name="time"))
    return df[df["volume"] > 0]


def empty() -> pd.DataFrame:
    return pd.DataFrame(columns=FIELDS, index=pd.DatetimeIndex([], name="time"), dtype=float)


# --------------------------------------------------------------------------- #
# sessions and cache
# --------------------------------------------------------------------------- #
def session_times(start, end) -> pd.DataFrame:
    """Forex sessions with ``open`` (17:00 New York the day before), ``close`` (17:00 on the day) and ``minutes``."""
    days = cal.sessions(start, end, cal.FOREX)
    out = pd.DataFrame(index=days)
    out["close"] = days + pd.Timedelta(hours=17)
    out["open"] = out["close"] - pd.Timedelta(days=1)
    out["minutes"] = 1440
    return out[["open", "close", "minutes"]]


def _dir(pair: str) -> Path:
    return config.INTRADAY_CACHE_DIR / "dukascopy" / pair


def _through(folder: Path) -> pd.Timestamp | None:
    p = folder / "state.json"
    return pd.Timestamp(json.loads(p.read_text(encoding="utf-8"))["through"]) if p.exists() else None


def _last_full_utc_day(now_utc: pd.Timestamp | None) -> pd.Timestamp:
    """The latest UTC day that ended more than an hour (plus the settle time) ago."""
    now = pd.Timestamp.now(tz="UTC") if now_utc is None else pd.Timestamp(now_utc)
    now = now.tz_localize("UTC") if now.tzinfo is None else now.tz_convert("UTC")
    lag = pd.Timedelta(minutes=60 + config.SESSION_SETTLE_MINUTES)
    return (now - lag).tz_localize(None).normalize() - pd.Timedelta(days=1)


def _write_month(folder: Path, month: pd.Period, frames: list[pd.DataFrame]) -> None:
    path = folder / f"{month}.parquet"
    parts = ([pd.read_parquet(path)] if path.exists() else []) + [f for f in frames if len(f)]
    if parts:
        df = pd.concat(parts)
        df = df[~df.index.duplicated(keep="last")].sort_index()
        df.to_parquet(path)


def download(pair: str, until: pd.Timestamp, fetch: Fetch | None = None) -> pd.Timestamp:
    """Download the UTC days from the cache's ``through`` up to and including ``until``. Returns the new ``through``.

    Saturdays are skipped (the market is closed from Friday 17:00 to Sunday 17:00
    New York time). Progress is saved after every month, so an interrupted
    download resumes where it stopped.
    """
    folder = _dir(pair)
    first = pd.Timestamp(config.FOREX_INTRADAY_DATA_START) - pd.Timedelta(days=1)
    through = _through(folder) or first
    stop = pd.Timestamp(until).normalize() + pd.Timedelta(days=1)
    if through >= stop:
        return through
    fetch = fetch or http_fetch()
    folder.mkdir(parents=True, exist_ok=True)
    day, month, frames = through, pd.Period(through, "M"), []

    def save() -> None:
        _write_month(folder, month, frames)
        (folder / "state.json").write_text(json.dumps({"through": f"{day:%Y-%m-%d}"}), encoding="utf-8")

    try:
        while day < stop:
            if pd.Period(day, "M") != month:
                save()
                log.info("dukascopy %s: downloaded through %s", pair, f"{day:%Y-%m-%d}")
                month, frames = pd.Period(day, "M"), []
            if day.day_of_week != 5:
                frames.append(parse_day(fetch(day_url(pair, day)), pair, day))
            day += pd.Timedelta(days=1)
    finally:   # keep what was downloaded, also when a request finally fails
        save()
    return day


def load_symbol(pair: str, end: pd.Timestamp, fetch: Fetch | None = None,
                now_utc: pd.Timestamp | None = None) -> pd.DataFrame:
    """1-minute bars of ``pair`` for every complete session from FOREX_INTRADAY_DATA_START through ``end``.

    Downloads what the cache lacks (only UTC days that are over). Returns only bars
    of sessions whose minutes are all inside downloaded days. Raises DukascopyError if
    nothing could be loaded.
    """
    from engine import forex
    forex.split_pair(pair)   # unsupported pair -> ForexError
    sessions = session_times(config.FOREX_INTRADAY_DATA_START, end)
    folder = _dir(pair)
    need = min(_last_full_utc_day(now_utc),
               (sessions["close"].iloc[-1].tz_localize(ET).tz_convert("UTC").tz_localize(None)).normalize())
    try:
        through = download(pair, need, fetch)
    except DukascopyError as exc:
        through = _through(folder)
        if through is None:
            raise
        log.warning("Dukascopy download for %s stopped at %s: %s", pair, f"{through:%Y-%m-%d}", exc)
    closes_utc = sessions["close"].dt.tz_localize(ET).dt.tz_convert("UTC").dt.tz_localize(None)
    complete = sessions[closes_utc <= through]
    if complete.empty:
        raise DukascopyError(f"no complete Dukascopy sessions for {pair} yet")
    frames = [pd.read_parquet(p) for p in sorted(folder.glob("*.parquet"))]
    if not frames:
        raise DukascopyError(f"no Dukascopy 1-minute data for {pair}")
    df = pd.concat(frames)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    lo, hi = complete["open"].iloc[0], complete["close"].iloc[-1]
    return df[(df.index > lo) & (df.index <= hi)]


def prefetch(pairs: list[str], end: pd.Timestamp | None = None) -> list[str]:
    """Fill the cache for ``pairs`` through the last completed forex session. Returns the pairs that failed."""
    end = cal.last_completed_session(calendar=cal.FOREX) if end is None else end
    failed, fetch = [], http_fetch()
    for p in sorted(set(pairs)):
        try:
            load_symbol(p, end, fetch)
        except Exception as exc:
            log.warning("Dukascopy download failed for %s: %s", p, exc)
            failed.append(p)
    return failed
