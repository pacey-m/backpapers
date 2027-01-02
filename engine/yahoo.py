"""Yahoo Finance daily closes (free, no keys): stocks, ETFs, indices, FX rates and crypto pairs.

Full histories come in batches of :data:`BATCH` tickers, so the whole library takes about a
minute. Yahoo's bars of a crypto pair are UTC days: the close of day D is the price at 24:00 UTC.
"""
from __future__ import annotations

import logging
import time

import pandas as pd

log = logging.getLogger(__name__)

BATCH = 40
BAR = ("Open", "High", "Low", "Volume")
#: Tries for a ticker that did not come back with its batch.
SINGLE_TRIES = 3


def _frame(raw: pd.DataFrame, ticker: str) -> pd.DataFrame | None:
    """One ticker's ``close`` (as traded), ``adj`` (adjusted), and the day's open, high, low and volume from a
    yfinance download."""
    if raw is None or raw.empty:
        return None
    if isinstance(raw.columns, pd.MultiIndex):
        if ("Close", ticker) not in raw.columns:
            return None
        close = raw[("Close", ticker)]
        adj = raw[("Adj Close", ticker)] if ("Adj Close", ticker) in raw.columns else close
        rest = {f: raw[(f, ticker)] for f in BAR if (f, ticker) in raw.columns}
    else:
        close, adj = raw["Close"], raw.get("Adj Close", raw["Close"])
        rest = {f: raw[f] for f in BAR if f in raw.columns}
    out = pd.DataFrame({"close": close, "adj": adj} | {f.lower(): s for f, s in rest.items()})
    out = out.apply(pd.to_numeric, errors="coerce")
    out = out.dropna(subset=["adj"]).astype(float)
    if out.empty:
        return None
    idx = pd.DatetimeIndex(out.index)
    out.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize().astype("datetime64[ns]")
    out.index.name = None
    return out[~out.index.duplicated(keep="last")].sort_index()


def _download(tickers: list[str], start) -> pd.DataFrame:
    import yfinance as yf   # imported lazily: the tests never need it

    return yf.download(tickers, start=f"{pd.Timestamp(start):%Y-%m-%d}", auto_adjust=False, actions=False,
                       progress=False, threads=True, multi_level_index=True)


def fetch(tickers: list[str], start) -> dict[str, pd.DataFrame]:
    """``{ticker: DataFrame(close, adj, open, high, low, volume)}`` from ``start`` on. A ticker Yahoo has nothing for is missing."""
    tickers = sorted(set(tickers))
    out: dict[str, pd.DataFrame] = {}
    for k in range(0, len(tickers), BATCH):
        batch = tickers[k:k + BATCH]
        try:
            raw = _download(batch, start)
        except Exception as exc:   # the tickers are then tried one by one
            log.warning("Yahoo batch failed: %s", exc)
            continue
        out |= {t: f for t in batch if (f := _frame(raw, t)) is not None}
    for t in tickers:
        for attempt in range(SINGLE_TRIES):
            if t in out:
                break
            time.sleep(2 * attempt)
            try:
                f = _frame(_download([t], start), t)
            except Exception as exc:
                log.info("Yahoo %s: %s", t, exc)
                continue
            if f is not None:
                out[t] = f
    return out
