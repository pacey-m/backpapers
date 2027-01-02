"""Alpaca market data (free plan): 1-minute and daily bars for US stocks and ETFs since 2016.

Used for the minute bars of intraday strategies and for the daily closes of the S&P 500's stocks,
delisted ones included. engine/download.py decides what to ask for and stores it.

Keys: ``APCA_API_KEY_ID`` and ``APCA_API_SECRET_KEY`` from the environment or the repo's ``.env``
(gitignored). A paper-trading account's keys are enough. The free plan allows 200 requests a
minute and refuses anything that reaches into the latest 15 minutes.

A minute bar is indexed by its END, US Eastern, tz-naive (the 09:30 bar is 09:31), raw as traded.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Callable

import pandas as pd

from engine import calendar as cal
from engine import config, web

ET = "America/New_York"
FIELDS = ["open", "high", "low", "close", "volume"]
#: fetch(path, params) -> decoded JSON. Tests pass a fake.
Fetch = Callable[[str, dict], dict]
PAGE = 10000


class AlpacaError(RuntimeError):
    """Alpaca refused a request, or no keys are set (message says why)."""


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


def http_fetch(keys: tuple[str, str] | None = None) -> Fetch:
    """A Fetch with the owner's keys. Raises AlpacaError if there are none."""
    keys = keys or api_keys()
    if keys is None:
        raise AlpacaError("no Alpaca keys: set APCA_API_KEY_ID / APCA_API_SECRET_KEY (see README)")
    limit = web.RateLimit(190 / 60)
    headers = {"APCA-API-KEY-ID": keys[0], "APCA-API-SECRET-KEY": keys[1], "Accept": "application/json"}

    def fetch(path: str, params: dict) -> dict:
        try:
            return json.loads(web.get(f"{config.ALPACA_DATA_URL}/{path}", params, headers, limit))
        except web.WebError as exc:
            hint = " (check APCA_API_KEY_ID / APCA_API_SECRET_KEY)" if exc.status in (401, 403) else ""
            raise AlpacaError(f"Alpaca {exc}{hint}") from exc
    return fetch


def symbol(ticker: str) -> str:
    """Alpaca's name of a ticker (share classes: BRK.B)."""
    return ticker.replace("-", ".")


def is_listed(ticker: str) -> bool:
    """Is ``ticker`` written like a US stock or ETF (not an index, a rate or a foreign listing)?"""
    return re.fullmatch(r"[A-Z]{1,5}([-.][A-Z])?", ticker) is not None


def get_bars(fetch: Fetch, symbols: list[str], timeframe: str, start: pd.Timestamp, end: pd.Timestamp,
             adjustment: str = "raw", asof: pd.Timestamp | None = None) -> dict[str, list[dict]]:
    """All bars of ``symbols`` between two UTC times (follows the page tokens; stops 16 minutes ago).

    ``asof``: the day on which the symbols meant the companies wanted (tickers change hands).
    """
    end = min(end, pd.Timestamp.now(tz="UTC").floor("min") - pd.Timedelta(minutes=16))
    params = {"symbols": ",".join(symbols), "timeframe": timeframe, "start": f"{start:%Y-%m-%dT%H:%M:%SZ}",
              "end": f"{end:%Y-%m-%dT%H:%M:%SZ}", "adjustment": adjustment, "feed": config.ALPACA_FEED,
              "limit": PAGE, "sort": "asc"}
    if asof is not None:
        params["asof"] = f"{pd.Timestamp(asof):%Y-%m-%d}"
    out: dict[str, list[dict]] = {s: [] for s in symbols}
    while start < end:
        page = fetch("bars", params)
        for sym, rows in (page.get("bars") or {}).items():
            out.setdefault(sym, []).extend(rows)
        token = page.get("next_page_token")
        if not token:
            break
        params = dict(params, page_token=token)
    return out


# --------------------------------------------------------------------------- #
# daily closes
# --------------------------------------------------------------------------- #
def daily_closes(bars: list[dict]) -> pd.Series:
    """Daily bars -> closes indexed by session date."""
    if not bars:
        return pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    idx = pd.to_datetime([b["t"] for b in bars], utc=True).tz_convert(ET).tz_localize(None).normalize()
    s = pd.Series([float(b["c"]) for b in bars], index=idx.astype("datetime64[ns]"))
    return s[~s.index.duplicated(keep="last")].sort_index()


def daily_bars(bars: list[dict]) -> pd.DataFrame:
    """Daily bars -> open, high, low, close and volume indexed by session date."""
    if not bars:
        return pd.DataFrame(columns=FIELDS, index=pd.DatetimeIndex([]), dtype=float)
    idx = pd.to_datetime([b["t"] for b in bars], utc=True).tz_convert(ET).tz_localize(None).normalize()
    df = pd.DataFrame({f: [float(b[f[0]]) for b in bars] for f in FIELDS}, index=idx.astype("datetime64[ns]"))
    return df[~df.index.duplicated(keep="last")].sort_index()


def fetch_bars(fetch: Fetch, symbols: list[str], first: pd.Timestamp, last: pd.Timestamp,
               asof: pd.Timestamp | None = None) -> dict[str, pd.DataFrame]:
    """Daily bars as traded for sessions ``first`` .. ``last``."""
    lo = pd.Timestamp(first).tz_localize("UTC")
    hi = pd.Timestamp(last).tz_localize("UTC") + pd.Timedelta(hours=23)
    return {s: daily_bars(b) for s, b in get_bars(fetch, symbols, "1Day", lo, hi, "raw", asof).items()}


def fetch_closes(fetch: Fetch, symbols: list[str], first: pd.Timestamp, last: pd.Timestamp,
                 adjustment: str = "raw", asof: pd.Timestamp | None = None) -> dict[str, pd.Series]:
    """Daily closes for sessions ``first`` .. ``last``; ``adjustment``: raw, split or all (dividends too)."""
    lo = pd.Timestamp(first).tz_localize("UTC")
    hi = pd.Timestamp(last).tz_localize("UTC") + pd.Timedelta(hours=23)
    got = get_bars(fetch, symbols, "1Day", lo, hi, adjustment, asof)
    return {s: daily_closes(b) for s, b in got.items()}


# --------------------------------------------------------------------------- #
# quotes
# --------------------------------------------------------------------------- #
def fetch_half_spreads(fetch: Fetch, symbols: list[str], start: pd.Timestamp, seconds: int) -> dict[str, float]:
    """Half the best bid-ask spread of each symbol in bps: the median quote in the ``seconds`` from
    ``start`` (US Eastern). A symbol without a quote is left out."""
    lo = pd.Timestamp(start).tz_localize(ET).tz_convert("UTC")
    params = {"symbols": ",".join(symbols), "start": f"{lo:%Y-%m-%dT%H:%M:%SZ}", "feed": config.ALPACA_FEED,
              "end": f"{lo + pd.Timedelta(seconds=seconds):%Y-%m-%dT%H:%M:%SZ}", "limit": PAGE, "sort": "asc"}
    seen: dict[str, list[float]] = {}
    while True:
        page = fetch("quotes", params)
        for sym, quotes in (page.get("quotes") or {}).items():
            seen.setdefault(sym, []).extend((q["ap"] - q["bp"]) / (q["ap"] + q["bp"]) * 1e4
                                            for q in quotes if q["ap"] > q["bp"] > 0)
        if not page.get("next_page_token"):
            return {s: float(pd.Series(x).median()) for s, x in seen.items() if x}
        params = dict(params, page_token=page["next_page_token"])


# --------------------------------------------------------------------------- #
# minute bars
# --------------------------------------------------------------------------- #
def session_times(start, end) -> pd.DataFrame:
    """NYSE sessions with ``open`` and ``close`` as US Eastern tz-naive timestamps and ``minutes``."""
    sched = cal.schedule(start, end)
    out = pd.DataFrame(index=sched.index)
    out["open"] = sched["market_open"].dt.tz_convert(ET).dt.tz_localize(None)
    out["close"] = sched["market_close"].dt.tz_convert(ET).dt.tz_localize(None)
    out["minutes"] = ((out["close"] - out["open"]) // pd.Timedelta(minutes=1)).astype(int)
    return out


def minute_frame(bars: list[dict], sessions: pd.DataFrame) -> pd.DataFrame:
    """Alpaca 1Min bars -> regular-hours bars indexed by END time."""
    if not bars:
        return pd.DataFrame(columns=FIELDS, index=pd.DatetimeIndex([], name="time"), dtype=float)
    start = pd.to_datetime([b["t"] for b in bars], utc=True).tz_convert(ET).tz_localize(None).astype("datetime64[ns]")
    df = pd.DataFrame({f: [b[f[0]] for b in bars] for f in FIELDS}, index=start, dtype=float)
    s = sessions.reindex(df.index.normalize())
    keep = s["open"].notna().to_numpy() & (df.index >= s["open"].to_numpy()) & (df.index < s["close"].to_numpy())
    df = df[keep]
    df.index = (df.index + pd.Timedelta(minutes=1)).rename("time")
    return df[~df.index.duplicated(keep="last")].sort_index()


def fetch_minutes(fetch: Fetch, tickers: list[str], first: pd.Timestamp, last: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """Regular-hours minute bars of ``tickers`` for the sessions from ``first`` to ``last``."""
    sessions = session_times(first, last)
    if sessions.empty:
        return {t: minute_frame([], sessions) for t in tickers}
    lo, hi = (pd.Timestamp(x).tz_localize(ET).tz_convert("UTC")
              for x in (sessions["open"].iloc[0], sessions["close"].iloc[-1]))
    got = get_bars(fetch, tickers, "1Min", lo, hi)
    return {t: minute_frame(got[t], sessions) for t in tickers}
