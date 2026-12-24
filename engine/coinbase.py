"""Coinbase public market data: 1-minute candles for crypto pairs (free, no keys, no account).

``GET {COINBASE_URL}/products/<PAIR>/candles?granularity=60&start=..&end=..`` returns at most 300
candles, newest first, each ``[time, low, high, open, close, volume]``; ``time`` is the bar START
in Unix seconds (UTC), ``start`` and ``end`` are inclusive. Minutes without a trade are missing
(engine/intraday.py fills them). A pair's full history is about 16,000 requests, 40 minutes.

On the crypto calendar every UTC day is a session from 00:00 to 24:00 (1,440 minutes), so its bars
END at 00:01 .. 24:00. engine/download.py stores them.
"""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config, web

#: fetch(path, params) -> decoded JSON (a list of candles). Tests pass a fake.
Fetch = Callable[[str, dict], list]
CANDLES_PER_REQUEST = 300
FIELDS = ["open", "high", "low", "close", "volume"]


def http_fetch() -> Fetch:
    """A Fetch for Coinbase's public API, inside its rate limit."""
    limit = web.RateLimit(config.COINBASE_REQUESTS_PER_SECOND)
    return lambda path, params: json.loads(web.get(f"{config.COINBASE_URL}/{path}", params, limit=limit, tries=6,
                                                   pause=2.0))


def candles_frame(rows: list) -> pd.DataFrame:
    """Coinbase candles -> DataFrame indexed by bar END time (UTC, tz-naive), sorted, no duplicates."""
    if not rows:
        return pd.DataFrame(columns=FIELDS, index=pd.DatetimeIndex([], name="time"), dtype=float)
    arr = np.asarray(rows, dtype=float)
    end = (pd.to_datetime(arr[:, 0].astype("int64"), unit="s") + pd.Timedelta(minutes=1)).astype("datetime64[ns]")
    df = pd.DataFrame({"open": arr[:, 3], "high": arr[:, 2], "low": arr[:, 1], "close": arr[:, 4],
                       "volume": arr[:, 5]}, index=pd.DatetimeIndex(end, name="time"))
    return df[~df.index.duplicated(keep="last")].sort_index()


def get_minutes(fetch: Fetch, pair: str, start: pd.Timestamp, stop: pd.Timestamp, workers: int = 4) -> pd.DataFrame:
    """All 1-minute bars of ``pair`` whose START is in [start, stop) (UTC, tz-naive), indexed by END time."""
    start, stop = pd.Timestamp(start), pd.Timestamp(stop)
    begins = pd.date_range(start, stop, freq=pd.Timedelta(minutes=CANDLES_PER_REQUEST), inclusive="left")

    def one(s: pd.Timestamp):
        e = min(s + pd.Timedelta(minutes=CANDLES_PER_REQUEST), stop) - pd.Timedelta(minutes=1)     # inclusive end
        return fetch(f"products/{pair}/candles", {"granularity": 60, "start": f"{s:%Y-%m-%dT%H:%M:%SZ}",
                                                  "end": f"{e:%Y-%m-%dT%H:%M:%SZ}"})

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        pages = list(pool.map(one, begins))
    df = candles_frame([c for page in pages if isinstance(page, list) for c in page])
    begin = df.index - pd.Timedelta(minutes=1)
    return df[(begin >= start) & (begin < stop)]


def fetch_minutes(fetch: Fetch, tickers: list[str], first: pd.Timestamp, last: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """Minute bars of each pair for the UTC days from ``first`` to ``last``."""
    stop = pd.Timestamp(last) + pd.Timedelta(days=1)
    return {t: get_minutes(fetch, t, first, stop) for t in tickers}


def session_times(start, end) -> pd.DataFrame:
    """Crypto sessions (UTC days) with ``open`` (00:00), ``close`` (24:00) as UTC tz-naive and ``minutes``."""
    days = cal.sessions(start, end, cal.CRYPTO)
    return pd.DataFrame({"open": days, "close": days + pd.Timedelta(days=1), "minutes": 1440}, index=days)
