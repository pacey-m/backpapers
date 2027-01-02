"""Daily bars: the open, high, low and volume of each session, for daily strategies that ask for them.

A daily strategy trades on closes. One that also needs the day's range or volume lists them in ``fields``
and finds them in ``ctx.bars`` (engine/interface.py), a table per field in the shape of ``prices``.

Stored in the vault as ``bars/<group>/<TICKER>.csv`` (group: nyse, crypto, sp500), written by the same nightly
download as the closes (engine/download.py). ``open``, ``high`` and ``low`` are ratios to that day's close and
``dollars`` is the value traded, because those four never change afterwards: a split or a dividend rescales
prices and share counts, not ratios and dollars. So a new day adds a row and a stored row is never touched.
Futures need no files: the data vault's CME bars are read for the contract held (engine/futures.py).
"""
from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from engine import config, store

log = logging.getLogger(__name__)

COLUMNS = ["open", "high", "low", "dollars"]
FIELDS = config.INTRADAY_FIELDS                 # open, high, low, close, volume
Read = Callable[[str], "pd.DataFrame | None"]


class BarsError(RuntimeError):
    """A strategy asks for daily bars that are not there."""


# --------------------------------------------------------------------------- #
# files
# --------------------------------------------------------------------------- #
def path(root: Path, group: str, ticker: str) -> Path:
    return root / "bars" / group / f"{store.safe(ticker)}.csv"


def read(root: Path | None, group: str, ticker: str) -> pd.DataFrame | None:
    p = path(root, group, ticker) if root is not None else None
    return store.read_csv(p) if p is not None and p.exists() else None


def ratios(raw: pd.DataFrame, in_dollars: bool = False) -> pd.DataFrame:
    """Bars as downloaded (open, high, low, close, volume) -> the rows that are stored.

    The close always lies within the day's range: a source's range that leaves it out (a rounding, a close set in
    an auction) is widened to it. ``in_dollars``: the source gives the value traded, not a number of shares.
    """
    raw = raw[(raw["close"] > 0).to_numpy()]
    out = pd.DataFrame({f: raw[f].where(raw[f] > 0) / raw["close"] for f in ("open", "high", "low")})
    top, bottom = out[["open", "high"]].max(axis=1).clip(lower=1.0), out[["open", "low"]].min(axis=1).clip(upper=1.0)
    out["high"], out["low"] = top.where(out["high"].notna()), bottom.where(out["low"].notna())
    out["dollars"] = raw["volume"] if in_dollars else raw["volume"] * raw["close"]
    return out.dropna(subset=["high", "low"])


def add(root: Path, group: str, ticker: str, raw: pd.DataFrame, end: pd.Timestamp, in_dollars: bool = False) -> None:
    """Add the sessions of ``raw`` after the last one stored, up to ``end``."""
    old = read(root, group, ticker)
    new = ratios(raw[raw.index <= end], in_dollars)
    if old is not None and len(old):
        new = new[new.index > old.index[-1]]
    if len(new):
        new = new.apply(lambda s: s.map(lambda x: float(f"{x:.6g}")))
        store.write_csv(path(root, group, ticker), new if old is None or not len(old) else pd.concat([old, new]))


# --------------------------------------------------------------------------- #
# what a strategy sees
# --------------------------------------------------------------------------- #
class DailyBars:
    """The bars of a market's tickers, each read when a strategy first asks for it."""

    def __init__(self, source: Read) -> None:
        self.source = source
        self._rows: dict[str, pd.DataFrame | None] = {}
        self._wide: dict[tuple, tuple] = {}         # keeps the prices too, so that their id is never reused

    def rows(self, ticker: str) -> pd.DataFrame | None:
        if ticker not in self._rows:
            self._rows[ticker] = self.source(ticker)
        return self._rows[ticker]

    def missing(self, tickers: list[str]) -> list[str]:
        return [t for t in tickers if (r := self.rows(t)) is None or not len(r)]

    def _table(self, field: str, prices: pd.DataFrame) -> pd.DataFrame:
        """``field`` for every ticker and session of ``prices`` (a day without trades: the close, and no volume)."""
        key = (field, id(prices))
        if key not in self._wide:
            column = "dollars" if field == "volume" else field
            out = {}
            for t in prices.columns:
                r = self.rows(t)
                if r is None or not len(r):
                    continue
                s = (r["volume"] if field == "volume" and "volume" in r else r[column]).reindex(prices.index)
                inside = (prices.index >= r.index[0]) & (prices.index <= r.index[-1])
                s = s.where(s.notna() | ~inside, 0.0 if field == "volume" else 1.0)
                if field == "volume":
                    out[t] = s if "volume" in r else s / prices[t]
                else:
                    out[t] = s * prices[t]
            self._wide[key] = (prices, pd.DataFrame(out, index=prices.index, columns=prices.columns, dtype=float))
        return self._wide[key][1]

    def window(self, fields, prices: pd.DataFrame, tickers: list[str], i: int, lookback: int) -> dict[str, pd.DataFrame]:
        """{field: a copy of its last ``lookback`` sessions up to row ``i`` of ``prices``}."""
        cut = slice(max(0, i - lookback + 1), i + 1)
        return {f: pd.DataFrame(self._table(f, prices)[tickers].iloc[cut].to_numpy(copy=True),
                                index=prices.index[cut], columns=list(tickers)) for f in fields if f != "close"}

    def fingerprint(self, tickers: list[str], upto: pd.Timestamp | None) -> str:
        """A hash of the stored rows of ``tickers`` up to ``upto`` (engine/library.py)."""
        h = hashlib.sha256()
        for t in sorted(tickers):
            r = self.rows(t)
            r = r if r is None or upto is None else r.loc[:upto]
            h.update(f"{t}|{'-' if r is None else len(r)}".encode())
            if r is not None and len(r):
                h.update(pd.util.hash_pandas_object(r, index=True).to_numpy().tobytes())
        return h.hexdigest()


_ASKED: set[tuple[str, str]] = set()        # downloaded by this process already: never asked for twice


def load(group: str, ticker: str, end: pd.Timestamp) -> pd.DataFrame | None:
    """The stored rows of one ticker up to ``end``: the vault's, else the local folder's, downloaded first. An
    index's stocks (``group`` not nyse or crypto) come from the nightly collection only."""
    rows = read(store.vault(), group, ticker)
    if rows is None and group in ("nyse", "crypto"):
        rows = read(store.local(), group, ticker)
        if (rows is None or rows.index[-1] < end) and (group, ticker) not in _ASKED:
            from engine import download
            _ASKED.add((group, ticker))
            for problem in download.daily(store.local(), group, [ticker], end):
                log.warning("%s", problem)
            rows = read(store.local(), group, ticker)
    return rows[rows.index <= end] if rows is not None else None


def of_market(calendar: str, end: pd.Timestamp) -> DailyBars:
    """The bars behind the market on ``calendar`` ("nyse", "crypto" or "futures")."""
    if calendar == "futures":
        from engine import futures
        return DailyBars(lambda t: futures.vault_bars(t))
    return DailyBars(lambda t: load(calendar, t, end))


def of_index(own: DailyBars | None, group: str, members, end: pd.Timestamp) -> DailyBars:
    """The bars behind an index universe: its stocks' (``group``), and ``own`` for the extra tickers."""
    members = set(members)
    return DailyBars(lambda t: load(group, t, end) if t in members else own.rows(t) if own is not None else None)
