"""Futures: continuous contracts from CME's daily settlement prices (Databento, private vault).

Tickers
-------
A futures ticker is a root from config.FUTURES_ROOTS followed by ``=F``, like Yahoo's
continuous tickers: ``"ES=F"`` is the E-mini S&P 500's front contract, ``"ES2=F"`` the
contract after it and ``"ES3=F"`` the one after that (config.FUTURES_MAX_RANK). Each is
a *continuous* series: it always holds one real contract and rolls to the next one.

Data
----
The owner's private data vault (repo backpapers-data, folder config.FUTURES_DATA_DIR)
holds, per market and year, CME's daily statistics (settlement price, open interest,
cleared volume per contract and trading day) and Databento's daily bars (vault/futures.py
there). The data is licensed and private: this module only reads it, and nothing derived
from it but strategy results is written into this repo.

A contract's price on a session is its official settlement price. Where the statistics leave a
contract out for a long time (natural gas from mid-2025: its symbols changed), the close of its
daily bar stands in (:func:`contracts`).

The vault grows only while its daily top-up (Databento, costs money) is switched on.
Until then the futures market ends on the vault's last date (:func:`last_date`):
backtests run through it, and new strategies' ledgers start on the real date they
were registered and wait for the top-up to fill in the sessions after it.

Which contract is held (the roll)
---------------------------------
Contract 1 is the one with the largest open interest among the nearest
config.FUTURES_ROLL_CANDIDATES months that have real open interest (at least
ROLL_MIN_SHARE of the day's largest, so thin serial months don't count), as CME
published it for the previous session (open interest is published the next morning,
so on session d only d-1's figure is known; without open interest, d-1's volume
decides). It never rolls back to an earlier month while the contract held still
trades: once the next contract has more open interest, the position moves there for
good. This is the standard open-interest roll, and it rolls before a contract's
delivery period because traders leave it first.
Contract k > 1 is the (k-1)-th listed month after contract 1 that has a price that day.
The contract chosen at the close of d is held from d's close to the next session's.

Prices a strategy sees
----------------------
A continuous series' return on session d is the return of the contract it held since
d-1's close: ``settle(c, d) / settle(c, d-1) - 1``. Prices are these returns chained
backwards from the current contract's latest settlement ("ratio back-adjusted"), so the
last price is a real price, every return is a real return and there are no jumps at
rolls; earlier levels are scaled. As with dividend-adjusted stocks, a new roll rescales
history, so use returns, ratios and moving averages, not fixed price levels.

Carry (roll yield)
------------------
``ctx.carry["ES=F"]`` is the annualised roll yield of the contract the ticker holds
against the next listed month: ``(ln F_held - ln F_next) / years between their months``
(0.05 = 5% a year: backwardation, a long position gains as the contract converges).
It is a signal only: futures prices already contain it, so it is not credited again.

Rolls cost money
----------------
Rolling sells one contract and buys the next, so on every roll the backtest pays
the cost of trading the position twice (engine/costs.py: rolled).
"""
from __future__ import annotations

import logging
import math
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from engine import config

log = logging.getLogger(__name__)

_MEMO: dict[tuple, "Continuous"] = {}
_LAST: dict[tuple, "pd.Timestamp | None"] = {}
FILL_LIMIT = 3    # trading days a contract's last price is carried over a gap in its data
HOLIDAY_GAP_DAYS = 10   # settlements missing for longer than this are missing data, not holidays
ROLL_MIN_SHARE = 0.05   # a month competes for the roll with at least this share of the largest open interest


class FuturesError(RuntimeError):
    """A futures ticker is unsupported or its data could not be read (message says why)."""


# --------------------------------------------------------------------------- #
# tickers
# --------------------------------------------------------------------------- #
def parse_ticker(ticker: str) -> tuple[str, int]:
    """``"ES=F"`` -> ``("ES", 1)``, ``"ES2=F"`` -> ``("ES", 2)``, ``"SR3=F"`` -> ``("SR3", 1)``.

    Raises FuturesError for a market without data or a rank above config.FUTURES_MAX_RANK.
    """
    if not (isinstance(ticker, str) and ticker.endswith(config.FUTURES_SUFFIX)):
        raise FuturesError(f"{ticker!r} is not a futures ticker (ROOT=F, e.g. ES=F)")
    body = ticker[: -len(config.FUTURES_SUFFIX)]
    if body in config.FUTURES_ROOTS:
        return body, 1
    m = re.fullmatch(r"(.+?)(\d)", body)
    if m and m.group(1) in config.FUTURES_ROOTS:
        rank = int(m.group(2))
        if 1 <= rank <= config.FUTURES_MAX_RANK:
            return m.group(1), rank
        raise FuturesError(f"{ticker!r}: contract {rank} is not available (1 to {config.FUTURES_MAX_RANK}: "
                           f"{m.group(1)}=F, {m.group(1)}2=F, ...)")
    roots = ", ".join(f"{r}=F" for r in config.FUTURES_ROOTS)
    raise FuturesError(f"{ticker!r} is not a supported futures market; use one of {roots} "
                       f"(add 2 or 3 before =F for the 2nd or 3rd contract, e.g. CL2=F)")


def data_dir() -> Path:
    return Path(config.FUTURES_DATA_DIR)


def available() -> bool:
    """True if the vault's futures data is on this machine (config.FUTURES_DATA_DIR)."""
    d = data_dir()
    return (d / "statistics").is_dir() or (d / "ohlcv-1d").is_dir()


def last_date() -> pd.Timestamp | None:
    """The latest weekday with data in the vault over all markets (None without data).

    The vault grows only while its daily top-up runs (repo backpapers-data). When the
    top-up is off or late, the futures market ends here (engine/data.py: load_market):
    futures strategies are backtested through this date, and their ledgers wait until
    newer data arrives (engine/ledger.py).
    """
    key = (str(data_dir()), "<last date>")
    if key not in _LAST:
        best = None
        if available():
            for schema in ("statistics", "ohlcv-1d"):
                for root in config.FUTURES_ROOTS:
                    files = sorted((data_dir() / schema / root).glob("*.csv"))
                    if not files:
                        continue
                    d = pd.to_datetime(pd.read_csv(files[-1], usecols=["date"], dtype={"date": str})["date"])
                    d = d[d.dt.day_of_week < 5]
                    if len(d) and (best is None or d.max() > best):
                        best = d.max()
        _LAST[key] = best
    return _LAST[key]


# --------------------------------------------------------------------------- #
# reading the vault
# --------------------------------------------------------------------------- #
def _read(schema: str, root: str, columns: list[str]) -> pd.DataFrame:
    files = sorted((data_dir() / schema / root).glob("*.csv"))
    if not files:
        return pd.DataFrame(columns=["date", "expiry", *columns])
    df = pd.concat([pd.read_csv(p, usecols=["date", "expiry", *columns], dtype={"date": str, "expiry": str})
                    for p in files], ignore_index=True)
    return df


def contracts(root: str) -> pd.DataFrame:
    """Every contract of ``root`` on every trading day it has data: one row per (date, expiry).

    Columns: date (Timestamp), expiry ("YYYY-MM"), price, oi (open interest of that day, published
    the next morning), volume (cleared volume, else the bar's volume). Weekend rows (Sunday evening
    bars) and non-trading weekdays are dropped.

    ``price`` is the settlement. The bar's close stands in only where the statistics have nothing
    for the contract within HOLIDAY_GAP_DAYS: before its first settlement, after its last, or in a
    long hole. A shorter hole is a holiday (a short evening session without a settlement) or a
    contract that did not trade, and gives no price.
    """
    if not available():
        raise FuturesError(f"futures data not found in {data_dir()} (the private data vault, repo "
                           "backpapers-data; set BACKPAPERS_VAULT_DIR to its folder)")
    stats = _read("statistics", root, ["settle", "open_interest", "cleared_volume"])
    bars = _read("ohlcv-1d", root, ["close", "volume"])
    df = pd.merge(stats, bars, on=["date", "expiry"], how="outer")
    if df.empty:
        raise FuturesError(f"no futures data for {root} in {data_dir()}")
    df["date"] = pd.to_datetime(df["date"])
    df = df[df["date"].dt.day_of_week < 5]
    for c in ("settle", "open_interest", "cleared_volume", "close", "volume"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    # CME lists a settlement of exactly 0 for months without one (far, untraded ones): missing.
    # (Negative settlements are real: WTI's May 2020 contract settled at -37.63.)
    df["settle"] = df["settle"].where(df["settle"] != 0)
    settled = df["settle"].notna().to_numpy()
    day = df["date"].to_numpy("datetime64[D]").astype("int64")
    contract_day = day + 1_000_000 * df["expiry"].map(_months).to_numpy("int64")     # a time line for each contract
    holiday = ~np.isin(day, day[settled]) & _in_short_hole(day, day[settled])
    untraded = _in_short_hole(contract_day, contract_day[settled])
    price = df["settle"].where(settled | holiday | untraded, df["close"])
    out = pd.DataFrame({"date": df["date"], "expiry": df["expiry"].astype(str), "price": price,
                        "oi": df["open_interest"],
                        "volume": df["cleared_volume"].where(df["cleared_volume"].notna(), df["volume"])})
    out = out.dropna(subset=["price"]).sort_values(["date", "expiry"])
    return out.drop_duplicates(["date", "expiry"], keep="last").reset_index(drop=True)


def _in_short_hole(days: np.ndarray, known: np.ndarray) -> np.ndarray:
    """For each of ``days`` (day numbers): is it between two ``known`` days at most HOLIDAY_GAP_DAYS apart?"""
    known = np.unique(known)
    if not len(known):
        return np.zeros(len(days), dtype=bool)
    at = np.searchsorted(known, days)
    gap = known[np.minimum(at, len(known) - 1)] - known[np.maximum(at - 1, 0)]
    return (at > 0) & (at < len(known)) & (gap <= HOLIDAY_GAP_DAYS)


def _months(expiry: str) -> int:
    y, m = expiry.split("-")
    return int(y) * 12 + int(m) - 1


# --------------------------------------------------------------------------- #
# continuous series
# --------------------------------------------------------------------------- #
@dataclass
class Continuous:
    """Continuous series of one root on its own trading dates (one row per date with data).

    ``held``: the contract (expiry) each rank holds from that date's close, columns 1..K.
    ``adjusted``: ratio back-adjusted prices per rank. ``index``: the same before it is scaled to
    the last price, so a new day leaves every older row as it was, to the last bit. ``rolled``: True
    where the held contract changed at that close. ``carry``: annualised roll yield per rank (NaN if
    unknown).
    """

    root: str
    held: pd.DataFrame
    adjusted: pd.DataFrame
    index: pd.DataFrame
    rolled: pd.DataFrame
    carry: pd.DataFrame


def build(df: pd.DataFrame, root: str = "", ranks: int = config.FUTURES_MAX_RANK) -> Continuous:
    """Continuous series from one root's contract rows (the frame :func:`contracts` returns)."""
    price = df.pivot(index="date", columns="expiry", values="price").sort_index()
    price = price.reindex(sorted(price.columns, key=_months), axis=1)
    oi = df.pivot(index="date", columns="expiry", values="oi").reindex_like(price)
    vol = df.pivot(index="date", columns="expiry", values="volume").reindex_like(price)
    dates, exp = price.index, list(price.columns)
    months = np.array([_months(e) for e in exp])
    # A contract missing a price for a day or two (no trade and no settlement row) keeps its
    # last price, so a gap gives a 0% day and the move is caught up next day, never lost. An
    # expired contract has no price: it is over, unless its data may just be late.
    over = price.bfill().isna().to_numpy() & (np.arange(len(dates)) < len(dates) - FILL_LIMIT)[:, None]
    px = price.ffill(limit=FILL_LIMIT).mask(over).to_numpy(float)
    # Known at the close of row i: open interest and volume of row i - 1 (published the next morning).
    oi_known = np.vstack([np.full((1, len(exp)), np.nan), oi.to_numpy(float)[:-1]])
    vol_known = np.vstack([np.full((1, len(exp)), np.nan), vol.to_numpy(float)[:-1]])

    n = len(dates)
    held = np.full((n, ranks), -1, dtype=int)
    front = -1
    for i in range(n):
        priced = ~np.isnan(px[i])
        if not priced.any():       # no prices at all today (cannot happen: rows come from prices)
            held[i] = held[i - 1] if i else -1
            continue
        # Open interest known at this close (else volume): what the roll is decided on.
        size = np.where(priced, np.nan_to_num(oi_known[i], nan=0.0), 0.0)
        if size.max() <= 0:
            size = np.where(priced, np.nan_to_num(vol_known[i], nan=0.0), 0.0)
        front_ok = front >= 0 and priced[front]
        if size.max() <= 0:        # nothing known yet: keep the contract, else take the nearest
            pick = front if front_ok else int(np.argmax(priced))
        else:
            # Candidates: the nearest ROLL_CANDIDATES months with real open interest (at least
            # ROLL_MIN_SHARE of the largest; thin serial months don't count), never one before
            # the contract held while it still trades.
            liquid = np.nonzero(size >= ROLL_MIN_SHARE * size.max())[0][:config.FUTURES_ROLL_CANDIDATES]
            ok = np.zeros(len(exp), dtype=bool)
            ok[liquid] = True
            if front_ok:
                ok[front] = True
                ok &= months >= months[front]
            pick = int(np.argmax(np.where(ok, size, -1.0)))
        front = pick
        later = [k for k in range(pick, len(exp)) if priced[k]]
        for r in range(ranks):
            held[i, r] = later[r] if r < len(later) else -1

    cols = list(range(1, ranks + 1))
    adjusted = np.full((n, ranks), np.nan)
    index = np.full((n, ranks), np.nan)
    rolled = np.zeros((n, ranks), dtype=bool)
    carry = np.full((n, ranks), np.nan)
    for r in range(ranks):
        rets = np.full(n, np.nan)
        for i in range(n):
            c = held[i, r]
            if i and c != held[i - 1, r] and held[i - 1, r] >= 0 and c >= 0:
                rolled[i, r] = True
            if i == 0 or held[i - 1, r] < 0:
                rets[i] = np.nan
                continue
            p0, p1 = px[i - 1, held[i - 1, r]], px[i, held[i - 1, r]]
            if not (p0 > 0) or np.isnan(p1):
                # no price for the held contract beyond the gap allowance, or a price at or
                # below zero (a contract in its last days, e.g. WTI May 2020): no return that day
                rets[i] = 0.0
                if not (p0 > 0) and not np.isnan(p0):
                    log.warning("%s contract %d: price %s on %s; return set to 0", root, r + 1, p0, dates[i - 1].date())
            else:
                rets[i] = p1 / p0 - 1.0
        start = int(np.argmax(held[:, r] >= 0)) if (held[:, r] >= 0).any() else n
        if start < n:
            growth = np.cumprod(1.0 + np.nan_to_num(rets[start:], nan=0.0))
            growth[0] = 1.0
            last_price = px[n - 1, held[n - 1, r]] if held[n - 1, r] >= 0 else np.nan
            adjusted[start:, r] = growth / growth[-1] * last_price
            index[start:, r] = growth
        for i in range(n):
            c = held[i, r]
            nxt = next((k for k in range(c + 1, len(exp)) if not np.isnan(px[i, k])), -1) if c >= 0 else -1
            if c >= 0 and nxt >= 0 and px[i, c] > 0 and px[i, nxt] > 0:
                years = (months[nxt] - months[c]) / 12.0
                carry[i, r] = (math.log(px[i, c]) - math.log(px[i, nxt])) / years
    held_exp = pd.DataFrame([[exp[k] if k >= 0 else None for k in row] for row in held], index=dates, columns=cols)
    return Continuous(root, held_exp, pd.DataFrame(adjusted, index=dates, columns=cols),
                      pd.DataFrame(index, index=dates, columns=cols),
                      pd.DataFrame(rolled, index=dates, columns=cols), pd.DataFrame(carry, index=dates, columns=cols))


def continuous(root: str) -> Continuous:
    """:func:`build` on the vault's data for ``root`` (memoised per process and data folder)."""
    key = (str(data_dir()), root)
    if key not in _MEMO:
        _MEMO[key] = build(contracts(root), root)
    return _MEMO[key]


def clear_cache() -> None:
    """Forget memoised series and the vault's last date (tests, or after the vault was updated)."""
    _MEMO.clear()
    _LAST.clear()


# --------------------------------------------------------------------------- #
# what engine/data.py uses
# --------------------------------------------------------------------------- #
def vault_close(ticker: str, start: pd.Timestamp) -> pd.Series:
    """Price provider for engine/data.py: adjusted daily prices of ``ticker`` from ``start``."""
    root, rank = parse_ticker(ticker)
    s = continuous(root).adjusted[rank].dropna()
    return s[s.index >= pd.Timestamp(start)].rename(ticker)


def vault_index(ticker: str) -> pd.Series:
    """:func:`vault_close` before it is scaled to the last price (MarketData.base)."""
    root, rank = parse_ticker(ticker)
    series = continuous(root)
    return series.index[rank][series.adjusted[rank].notna()].rename(ticker)


def vault_bars(ticker: str) -> pd.DataFrame:
    """Daily bars of ``ticker`` (engine/bars.py): open, high and low as ratios to the settlement, and the number
    of contracts traded, of the contract held during the day (the one from the close before)."""
    from engine import bars

    root, rank = parse_ticker(ticker)
    held = continuous(root).held[rank].shift().dropna()
    day = _read("ohlcv-1d", root, ["open", "high", "low", "volume"])
    day["date"] = pd.to_datetime(day["date"])
    day = day.merge(contracts(root).rename(columns={"price": "close"})[["date", "expiry", "close"]],
                    on=["date", "expiry"]).drop_duplicates(["date", "expiry"], keep="last")
    mine = held.rename("expiry").rename_axis("date").reset_index().merge(day, on=["date", "expiry"]).set_index("date")
    return bars.ratios(mine).drop(columns="dollars").join(mine["volume"].fillna(0.0))


def _on_sessions(frame: pd.DataFrame, sessions: pd.DatetimeIndex, how: str) -> pd.DataFrame:
    """Put a per-trading-date frame on ``sessions``: 'last' known value, or 'any' event since the last session."""
    if how == "any":
        pos = sessions.searchsorted(frame.index, side="left")
        ok = pos < len(sessions)
        hit = frame[ok].groupby(sessions[pos[ok]]).any()
        return hit.reindex(sessions, fill_value=False).astype(bool)
    return frame.reindex(frame.index.union(sessions)).ffill().reindex(sessions)


def carry_frame(tickers: list[str], sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """Annual roll yield per session and ticker (known at that close; NaN where unknown)."""
    out = {}
    for t in tickers:
        root, rank = parse_ticker(t)
        out[t] = _on_sessions(continuous(root).carry[[rank]], sessions, "last")[rank]
    return pd.DataFrame(out, index=sessions)


def roll_frame(tickers: list[str], sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """True where a ticker's contract changes at that session's close (a roll, which trades the position twice)."""
    out = {}
    for t in tickers:
        root, rank = parse_ticker(t)
        out[t] = _on_sessions(continuous(root).rolled[[rank]], sessions, "any")[rank]
    return pd.DataFrame(out, index=sessions).astype(bool)


def held_frame(tickers: list[str], sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """The contract month ("YYYY-MM") each ticker holds after each session's close (for reports)."""
    out = {}
    for t in tickers:
        root, rank = parse_ticker(t)
        out[t] = _on_sessions(continuous(root).held[[rank]], sessions, "last")[rank]
    return pd.DataFrame(out, index=sessions)
