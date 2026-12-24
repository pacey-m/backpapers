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
10-20 minutes.

Sessions
--------
A forex session D is the FX trading day from 17:00 New York time on the previous
calendar day to 17:00 on D (1,440 minutes; Monday's opens on Sunday at 17:00).
Times are New York clock time, tz-naive, like NYSE intraday data; daylight-saving
changes happen on Sundays at 02:00, when the market is closed, so no session spans
one. Prices are bids; the cost model (config.FOREX_COST_BPS) covers the spread.

A UTC day is requested only once it has been over for an hour and a half (last_full_day), and only
sessions whose minutes all lie inside stored days are used (complete_sessions), so a session is
never half filled. engine/download.py stores the bars.
"""
from __future__ import annotations

import http.client
import lzma
import struct
import time
import urllib.parse
from typing import Callable

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config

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
# sessions
# --------------------------------------------------------------------------- #
def session_times(start, end) -> pd.DataFrame:
    """Forex sessions with ``open`` (17:00 New York the day before), ``close`` (17:00 on the day) and ``minutes``."""
    days = cal.sessions(start, end, cal.FOREX)
    out = pd.DataFrame(index=days)
    out["close"] = days + pd.Timedelta(hours=17)
    out["open"] = out["close"] - pd.Timedelta(days=1)
    out["minutes"] = 1440
    return out[["open", "close", "minutes"]]


def last_full_day(now_utc: pd.Timestamp | None = None) -> pd.Timestamp:
    """The latest UTC day that ended more than an hour (plus the settle time) ago."""
    now = pd.Timestamp.now(tz="UTC") if now_utc is None else pd.Timestamp(now_utc)
    now = now.tz_localize("UTC") if now.tzinfo is None else now.tz_convert("UTC")
    lag = pd.Timedelta(minutes=60 + config.SESSION_SETTLE_MINUTES)
    return (now - lag).tz_localize(None).normalize() - pd.Timedelta(days=1)


def fetch_minutes(fetch: Fetch, tickers: list[str], first: pd.Timestamp, last: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """Minute bars of each pair for the UTC days from ``first`` to ``last`` (no requests for Saturdays:
    the market is closed from Friday 17:00 to Sunday 17:00 New York time)."""
    days = [d for d in pd.date_range(first, last, freq="D") if d.day_of_week != 5]
    out = {}
    for t in tickers:
        frames = [f for f in (parse_day(fetch(day_url(t, d)), t, d) for d in days) if len(f)]
        df = pd.concat(frames) if frames else empty()
        out[t] = df[~df.index.duplicated(keep="last")].sort_index()
    return out


def complete_sessions(sessions: pd.DataFrame, through: pd.Timestamp) -> pd.DataFrame:
    """The ``sessions`` whose minutes all lie in UTC days up to and including ``through``."""
    closes = sessions["close"].dt.tz_localize(ET).dt.tz_convert("UTC").dt.tz_localize(None)
    return sessions[closes <= pd.Timestamp(through) + pd.Timedelta(days=1)]
