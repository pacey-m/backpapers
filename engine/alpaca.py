"""Alpaca market data (free plan): 1-minute and daily bars for US stocks and ETFs.

Used only by intraday strategies (rebalance "I", engine/intraday.py). Daily
strategies keep using Yahoo closes (engine/data.py).

Keys
----
``APCA_API_KEY_ID`` and ``APCA_API_SECRET_KEY`` from the environment, or from a
``.env`` file in the repo root (gitignored, never committed). Keys from an
Alpaca paper-trading account are enough. The free plan serves historical SIP
data (all US exchanges) from 2016 on, except the latest 15 minutes; this
module only asks for sessions that closed at least 30 minutes ago.

Without keys nothing is downloaded and the cache is used as it is. The AI
pipeline relies on this: generated code runs in child processes that never
see the keys, after the parent process has filled the cache (:func:`prefetch`).

Cache (``data/cache/intraday/``, gitignored; market data is never committed)
-------------------------------------------------------------------------------
* ``<T>.minute.parquet``: RAW (unadjusted) regular-hours 1-minute bars. Index =
  bar END time, US Eastern, tz-naive (Alpaca stamps a bar with its start; the
  09:30 bar becomes 09:31). Columns open, high, low, close, volume. Raw bars
  never change, so each run only downloads sessions after the last cached one.
* ``<T>.daily.parquet``: daily closes three ways: ``raw``, ``split`` (split
  adjusted) and ``all`` (split and dividend adjusted), indexed by session date.
  Re-downloaded whenever a newer session is needed, because a new dividend or
  split changes every adjusted close before it. engine/intraday.py multiplies
  a session's minute prices by ``all / raw`` and divides its volume by
  ``split / raw``, which is exactly how adjusted bars are built.
"""
from __future__ import annotations

import json
import logging
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config

log = logging.getLogger(__name__)

ET = "America/New_York"
#: fetch(path, params) -> decoded JSON. Tests pass a fake.
Fetch = Callable[[str, dict], dict]


class AlpacaError(RuntimeError):
    """Alpaca refused a request or returned something unusable (message says why)."""


# --------------------------------------------------------------------------- #
# keys and HTTP
# --------------------------------------------------------------------------- #
def _dotenv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def api_keys() -> tuple[str, str] | None:
    """(key id, secret) from the environment or the repo's .env file, or None."""
    env = _dotenv(config.ROOT / ".env")
    key = os.environ.get("APCA_API_KEY_ID") or env.get("APCA_API_KEY_ID")
    secret = os.environ.get("APCA_API_SECRET_KEY") or env.get("APCA_API_SECRET_KEY")
    return (key, secret) if key and secret else None


def http_fetch(keys: tuple[str, str], retries: int = 5) -> Fetch:
    """A Fetch that calls the Alpaca data API with ``keys`` (retries 429 and 5xx)."""
    def fetch(path: str, params: dict) -> dict:
        url = f"{config.ALPACA_DATA_URL}/{path}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={"APCA-API-KEY-ID": keys[0], "APCA-API-SECRET-KEY": keys[1],
                                                   "Accept": "application/json"})
        last = ""
        for attempt in range(retries):
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    time.sleep(0.35)   # stay under the free plan's 200 requests a minute
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8", "replace")[:300]
                if exc.code == 429 or exc.code >= 500:
                    last = f"HTTP {exc.code} {body}"
                    time.sleep(15 * (attempt + 1))
                    continue
                hint = " (check APCA_API_KEY_ID / APCA_API_SECRET_KEY)" if exc.code in (401, 403) else ""
                raise AlpacaError(f"Alpaca {path} HTTP {exc.code}: {body}{hint}") from exc
            except (urllib.error.URLError, TimeoutError) as exc:
                last = str(exc)
                time.sleep(5 * (attempt + 1))
        raise AlpacaError(f"Alpaca {path} failed after {retries} tries: {last}")
    return fetch


def get_bars(fetch: Fetch, symbol: str, timeframe: str, start: pd.Timestamp, end: pd.Timestamp,
             adjustment: str = "raw") -> list[dict]:
    """All bars for one symbol between two UTC times (follows next_page_token)."""
    params = {"symbols": symbol, "timeframe": timeframe, "start": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
              "end": end.strftime("%Y-%m-%dT%H:%M:%SZ"), "adjustment": adjustment, "feed": config.ALPACA_FEED,
              "limit": 10000, "sort": "asc"}
    out: list[dict] = []
    while True:
        page = fetch("bars", params)
        out += (page.get("bars") or {}).get(symbol) or []
        token = page.get("next_page_token")
        if not token:
            return out
        params = dict(params, page_token=token)


# --------------------------------------------------------------------------- #
# schedule
# --------------------------------------------------------------------------- #
def session_times(start, end) -> pd.DataFrame:
    """NYSE sessions with ``open`` and ``close`` as US Eastern tz-naive timestamps and ``minutes``."""
    sched = cal.schedule(start, end)
    out = pd.DataFrame(index=sched.index)
    out["open"] = sched["market_open"].dt.tz_convert(ET).dt.tz_localize(None)
    out["close"] = sched["market_close"].dt.tz_convert(ET).dt.tz_localize(None)
    out["minutes"] = ((out["close"] - out["open"]) // pd.Timedelta(minutes=1)).astype(int)
    return out


# --------------------------------------------------------------------------- #
# parsing
# --------------------------------------------------------------------------- #
def minute_frame(bars: list[dict], sessions: pd.DataFrame) -> pd.DataFrame:
    """Alpaca 1Min bars -> regular-hours bars indexed by END time (US Eastern, tz-naive)."""
    cols = ["open", "high", "low", "close", "volume"]
    if not bars:
        return pd.DataFrame(columns=cols, index=pd.DatetimeIndex([], name="time"), dtype=float)
    start = pd.to_datetime([b["t"] for b in bars], utc=True).tz_convert(ET).tz_localize(None)
    df = pd.DataFrame({"open": [b["o"] for b in bars], "high": [b["h"] for b in bars],
                       "low": [b["l"] for b in bars], "close": [b["c"] for b in bars],
                       "volume": [b["v"] for b in bars]}, index=start, dtype=float)
    day = df.index.normalize()
    s = sessions.reindex(day)
    keep = s["open"].notna().to_numpy() & (df.index >= s["open"].to_numpy()) & (df.index < s["close"].to_numpy())
    df = df[keep]
    df.index = (df.index + pd.Timedelta(minutes=1)).rename("time")
    return df[~df.index.duplicated(keep="last")].sort_index()


def daily_frame(raw: list[dict], split: list[dict], full: list[dict]) -> pd.DataFrame:
    """Three daily bar lists -> closes ``raw``, ``split``, ``all`` indexed by session date."""
    def closes(bars: list[dict]) -> pd.Series:
        if not bars:
            return pd.Series(dtype=float)
        idx = pd.to_datetime([b["t"] for b in bars], utc=True).tz_convert(ET).tz_localize(None).normalize()
        s = pd.Series([float(b["c"]) for b in bars], index=idx)
        return s[~s.index.duplicated(keep="last")]
    return pd.DataFrame({"raw": closes(raw), "split": closes(split), "all": closes(full)}).sort_index()


# --------------------------------------------------------------------------- #
# cache
# --------------------------------------------------------------------------- #
def _path(ticker: str, kind: str) -> Path:
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in ticker)
    return config.INTRADAY_CACHE_DIR / f"{safe}.{kind}.parquet"


def _utc(ts: pd.Timestamp) -> pd.Timestamp:
    return pd.Timestamp(ts).tz_localize(ET).tz_convert("UTC")


def load_symbol(ticker: str, end: pd.Timestamp, fetch: Fetch | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Raw minute bars and daily closes for ``ticker`` through session ``end`` (cached).

    With ``fetch`` None (no keys), the cache is returned as it is; a ticker with
    no cache raises AlpacaError.
    """
    mpath, dpath = _path(ticker, "minute"), _path(ticker, "daily")
    minutes = pd.read_parquet(mpath) if mpath.exists() else None
    daily = pd.read_parquet(dpath) if dpath.exists() else None
    end = pd.Timestamp(end).normalize()
    if fetch is None and (minutes is None or daily is None):
        raise AlpacaError(f"no intraday data for {ticker}: set APCA_API_KEY_ID / APCA_API_SECRET_KEY "
                          "(see README) so it can be downloaded")
    first = pd.Timestamp(config.INTRADAY_DATA_START)
    have = minutes.index.max().normalize() if minutes is not None and len(minutes) else None
    if fetch is not None and (have is None or have < end):
        from_day = first if have is None else cal.next_session(have)
        if from_day <= end:
            sessions = session_times(from_day, end)
            bars = get_bars(fetch, ticker, "1Min", _utc(sessions["open"].iloc[0]), _utc(sessions["close"].iloc[-1]))
            new = minute_frame(bars, sessions)
            minutes = new if minutes is None else pd.concat([minutes, new])
            minutes = minutes[~minutes.index.duplicated(keep="last")].sort_index()
            config.INTRADAY_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            minutes.to_parquet(mpath)
    if fetch is not None and (daily is None or daily.index.max() < end):
        # The free plan refuses any request reaching into the latest 15 minutes (HTTP 403
        # "recent SIP data", 2026-12-23), so the end never passes now - 16 minutes.
        lo = _utc(first)
        hi = min(_utc(end + pd.Timedelta(hours=23)),
                 pd.Timestamp.now(tz="UTC").floor("min") - pd.Timedelta(minutes=16))
        daily = daily_frame(get_bars(fetch, ticker, "1Day", lo, hi, "raw"),
                            get_bars(fetch, ticker, "1Day", lo, hi, "split"),
                            get_bars(fetch, ticker, "1Day", lo, hi, "all"))
        daily = daily[daily.index <= end]
        config.INTRADAY_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        daily.to_parquet(dpath)
    assert minutes is not None and daily is not None
    return minutes[minutes.index.normalize() <= end], daily[daily.index <= end]


def prefetch(tickers: list[str], end: pd.Timestamp | None = None,
             errors: dict[str, str] | None = None) -> list[str]:
    """Fill the cache for ``tickers`` (needs keys). Returns the tickers that failed;
    ``errors``, if given, receives each failure's message."""
    keys = api_keys()
    if keys is None or not tickers:
        return list(tickers) if keys is None else []
    end = cal.last_completed_session() if end is None else end
    fetch, failed = http_fetch(keys), []
    for t in sorted(set(tickers)):
        try:
            load_symbol(t, end, fetch)
        except Exception as exc:
            log.warning("intraday download failed for %s: %s", t, exc)
            failed.append(t)
            if errors is not None:
                errors[t] = f"{type(exc).__name__}: {exc}"[:300]
    return failed


def price_factors(daily: pd.DataFrame, sessions: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    """Per session: price multiplier (all / raw) and volume divisor (split / raw); 1.0 where unknown."""
    d = daily.reindex(daily.index.union(sessions)).ffill().bfill().reindex(sessions)
    with np.errstate(divide="ignore", invalid="ignore"):
        px = np.array(d["all"] / d["raw"], dtype=float)
        vol = np.array(d["split"] / d["raw"], dtype=float)
    px[~np.isfinite(px)] = 1.0
    vol[~np.isfinite(vol)] = 1.0
    return px, vol
