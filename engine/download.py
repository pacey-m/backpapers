"""Bring stored market data up to date: the only module that asks the data sources for anything.

Every function takes the folder to update (``root``): the data vault when engine/collect.py runs
once a day, or the local folder when a loader needs a series the vault does not have yet. The
files are the same in both (engine/store.py). Each returns a list of problems, one line each: a
ticker that failed keeps the rows it had, and the others go on.
"""
from __future__ import annotations

import logging
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from engine import calendar as cal
from engine import config, store, web

log = logging.getLogger(__name__)

OVERLAP_DAYS = 45      # an update asks for this much again, to chain on and to see late corrections
SYMBOLS = 100          # Alpaca symbols per request
CENTS = 0.01           # Alpaca rounds adjusted prices to cents


# --------------------------------------------------------------------------- #
# daily closes
# --------------------------------------------------------------------------- #
def daily(root: Path, group: str, tickers: list[str], end: pd.Timestamp, fetch=None) -> list[str]:
    """Yahoo daily closes (``group`` "nyse" or "crypto") through session ``end``."""
    if not tickers:
        return []
    from engine import yahoo

    got = (fetch or yahoo.fetch)(sorted(set(tickers)), config.DATA_START)
    problems = []
    for t in sorted(set(tickers)):
        if t not in got:
            problems.append(f"{t}: Yahoo returned no prices")
            continue
        # Only exchange-listed prices can have an unapplied split; indices and coins really move that much.
        splits = group == "nyse" and not t.startswith("^")
        problems += _merge(root, group, t, got[t]["close"], got[t]["adj"], end, splits=splits)
    return problems


def _merge(root: Path, group: str, ticker: str, close: pd.Series, adj: pd.Series, end: pd.Timestamp,
           tick: float = 0.0, splits: bool = True) -> list[str]:
    old = store.read_daily(root, group, ticker)
    rows, note = store.merge_daily(old, close, adj, end, tick, splits)
    if len(rows) and (old is None or not rows.equals(old)):
        store.write_csv(store.daily_path(root, group, ticker), rows)
    if note:
        log.info("%s: %s", ticker, note)
    return [] if len(rows) else [f"{ticker}: no prices through {end:%Y-%m-%d}"]


def universe(root: Path, name: str, end: pd.Timestamp, fetch=None) -> list[str]:
    """The membership sources of index ``name`` and the closes of every stock that was ever a member
    (Alpaca), through NYSE session ``end``."""
    from engine import alpaca
    from engine import universe as uni

    problems = []
    for key in uni.SOURCES:
        path = uni.source_path(root, name, key)
        try:
            text = uni.fetch_source(name, key)
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                store.write_text(path, text)
        except Exception as exc:       # a good older copy stays in use
            problems.append(f"{name} {key} list: {exc}")
    members, _ = uni.load_membership(name, cal.sessions(config.DATA_START, end), root)
    group = uni.GROUPS[name]
    index_path = root / "daily" / group / "index.json"
    done = store.read_json(index_path)
    todo = uni.wanted_prices(members, done, end)
    try:
        fetch = fetch or (alpaca.http_fetch() if todo else None)
    except alpaca.AlpacaError as exc:
        return problems + [str(exc)]
    first = pd.Timestamp(config.UNIVERSE_DATA_START)
    for asof, tickers in todo.items():
        # The same company as last time: only the recent rows. A new ticker, or one whose company
        # is looked up as of another day now, gets its whole history.
        recent = [t for t in tickers if t in done and done[t]["asof"] == asof]
        starts = {first: [t for t in tickers if t not in set(recent)]}
        if recent:
            since = min(pd.Timestamp(done[t]["end"]) for t in recent) - pd.Timedelta(days=OVERLAP_DAYS)
            starts.setdefault(max(first, since), []).extend(recent)
        for start, names in starts.items():
            for k in range(0, len(names), SYMBOLS):
                batch = names[k:k + SYMBOLS]
                try:
                    raw = alpaca.fetch_closes(fetch, batch, start, end, "raw", asof)
                    adj = alpaca.fetch_closes(fetch, batch, start, end, "all", asof)
                except alpaca.AlpacaError as exc:
                    problems.append(f"{name}: {exc}")
                    continue
                for t in batch:
                    if len(adj[t]):
                        _merge(root, group, t, raw[t], adj[t], end, CENTS)
                    done[t] = {"asof": asof, "end": f"{end:%Y-%m-%d}"}
                store.write_json(index_path, done)
    return problems


# --------------------------------------------------------------------------- #
# minute bars
# --------------------------------------------------------------------------- #
def _source(group: str):
    from engine import alpaca, coinbase, dukascopy

    return {"stocks": (alpaca, config.INTRADAY_DATA_START, "Y"),
            "crypto": (coinbase, config.CRYPTO_INTRADAY_DATA_START, "M"),
            "forex": (dukascopy, config.FOREX_INTRADAY_DATA_START, "M")}[group]


def _chunks(first: pd.Timestamp, last: pd.Timestamp, freq: str) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """[first, last] cut at year or month ends."""
    out = []
    while first <= last:
        stop = min(last, pd.Period(first, freq).end_time.normalize())
        out.append((first, stop))
        first = stop + pd.Timedelta(days=1)
    return out


def minutes(root: Path, group: str, tickers: list[str], end: pd.Timestamp, fetch=None, by_day: bool = False,
            workers: int = 1) -> list[str]:
    """1-minute bars of ``tickers`` (``group`` "stocks", "crypto" or "forex") through day ``end``.

    A ticker's missing history is stored chunk by chunk, so an interrupted download goes on
    where it stopped. With ``by_day`` (the vault), days in the running month go into one file a
    day for all tickers (store.add_minutes).
    """
    if not tickers:
        return []
    source, start, freq = _source(group)
    if group == "forex":
        end = min(end, source.last_full_day())
    tickers, end, first = sorted(set(tickers)), pd.Timestamp(end), pd.Timestamp(start)
    if group == "forex":
        first -= pd.Timedelta(days=1)       # the first session opens the evening before
    try:
        fetch = fetch or source.http_fetch()
    except Exception as exc:                # no Alpaca keys
        return [str(exc)]
    problems = stock_factors(root, tickers, end, fetch) if group == "stocks" else []
    state = store.minute_state(root, group)
    month = pd.Period(end, "M").start_time
    jobs = []                               # (tickers, first day, last day), in order for each ticker
    groups: dict[pd.Timestamp, list[str]] = {}
    for t in tickers:
        since = state[t] + pd.Timedelta(days=1) if t in state else first
        if since < month or not by_day:     # history: one ticker at a time
            jobs += [([t], lo, hi) for lo, hi in _chunks(since, end if not by_day else month - pd.Timedelta(days=1), freq)]
            since = month if by_day else end + pd.Timedelta(days=1)
        if since <= end:                    # the running month: every ticker at once
            groups.setdefault(since, []).append(t)
    recent = [(names, since, end) for since, names in groups.items()]
    broken: set[str] = set()
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for part, daily_file in ((jobs, False), (recent, by_day)):
            waiting = deque((names, lo, hi, pool.submit(source.fetch_minutes, fetch, names, lo, hi))
                            for names, lo, hi in part)
            while waiting:                  # let go of each answer once stored: together they are gigabytes
                names, lo, hi, future = waiting.popleft()
                try:
                    bars = future.result()
                except Exception as exc:
                    problems.append(f"{', '.join(names)}: {exc}")
                    broken.update(names)
                    continue
                for through, some in _believable(root, group, bars, lo, hi, end, problems).items():
                    some = {t: b for t, b in some.items() if t not in broken}    # never leave a hole behind
                    if some and through >= lo:
                        store.add_minutes(root, group, some, through, daily_file)
                    if through < hi:
                        broken.update(some)
    for t in tickers:
        if (t not in state and t in store.minute_state(root, group)
                and not any((store.minute_dir(root, group) / store.safe(t)).glob("*.parquet"))):
            store.forget_minutes(root, group, t)
            problems.append(f"{t}: no minute data (check the ticker)")
    return problems


def _believable(root: Path, group: str, bars: dict[str, pd.DataFrame], lo: pd.Timestamp, hi: pd.Timestamp,
                end: pd.Timestamp, problems: list[str]) -> dict[pd.Timestamp, dict[str, pd.DataFrame]]:
    """``{last day to store: {ticker: bars}}``. A recent day on which a ticker traded but came
    back without a single minute is not stored (the source was late): the next run asks again."""
    out: dict[pd.Timestamp, dict[str, pd.DataFrame]] = {}
    for t, b in bars.items():
        through = hi
        if group == "stocks":
            days = store.read_daily_factors(root, t)
            days = days.index[(days.index >= lo) & (days.index <= hi)] if days is not None else pd.DatetimeIndex([])
        elif group == "crypto":
            days = pd.date_range(lo, hi, freq="D")
        else:
            days = pd.DatetimeIndex([])
        days = days[days > end - pd.Timedelta(days=7)]
        empty = days[~days.isin((b.index - pd.Timedelta(minutes=1)).normalize())]
        if len(empty):
            through = empty[0] - pd.Timedelta(days=1)
            b = b[(b.index - pd.Timedelta(minutes=1)).normalize() <= through]
            problems.append(f"{t}: no minute bars yet for {empty[0]:%Y-%m-%d}")
        out.setdefault(through, {})[t] = b
    return out


def stock_factors(root: Path, tickers: list[str], end: pd.Timestamp, fetch) -> list[str]:
    """Daily closes as traded, split-adjusted and fully adjusted, which turn raw minute bars into
    adjusted ones (engine/intraday.py)."""
    from engine import alpaca

    problems = []
    starts: dict[pd.Timestamp, list[str]] = {}
    for t in tickers:
        old = store.read_daily_factors(root, t)
        if old is None or not len(old):
            starts.setdefault(pd.Timestamp(config.INTRADAY_DATA_START), []).append(t)
        elif old.index[-1] < end:
            since = max(old.index[0], old.index[-1] - pd.Timedelta(days=OVERLAP_DAYS))
            starts.setdefault(since, []).append(t)
    for start, names in starts.items():
        for k in range(0, len(names), SYMBOLS):
            batch = names[k:k + SYMBOLS]
            try:
                raw, split, full = (alpaca.fetch_closes(fetch, batch, start, end, a) for a in ("raw", "split", "all"))
            except alpaca.AlpacaError as exc:
                problems.append(str(exc))
                continue
            for t in batch:
                old = store.read_daily_factors(root, t)
                rows, note = store.merge_daily(old, raw[t], full[t], end, CENTS)
                if not len(rows):
                    problems.append(f"{t}: no daily bars (check the ticker)")
                    continue
                by_split, _ = store.chain(old["split"] if old is not None else None, split[t][split[t].index <= end], CENTS)
                rows["split"] = by_split.reindex(rows.index).ffill()
                if old is None or not rows.equals(old):
                    store.write_csv(store.factors_path(root, t), rows)
                if note:
                    log.info("%s: %s", t, note)
    return problems


# --------------------------------------------------------------------------- #
# small source files
# --------------------------------------------------------------------------- #
def forex(root: Path, end: pd.Timestamp) -> list[str]:
    """The ECB's reference rates and the FRED interest rates."""
    from engine import forex as fx

    problems = []
    for name, fetch in ((fx.ECB_FILE, fx.fetch_ecb), (fx.RATES_FILE, fx.fetch_rates)):
        try:
            store.write_csv(root / name, fetch())
        except web.WebError as exc:         # the stored file stays in use
            problems.append(str(exc))
    return problems


def factors(root: Path) -> list[str]:
    """The Fama-French factors, at most once every config.FF_REFRESH_DAYS days."""
    from engine import data

    path = root / data.FACTORS_FILE
    stamp = root / "factors" / "downloaded.json"
    last = store.read_json(stamp).get("on")
    if path.exists() and last and (pd.Timestamp.now() - pd.Timestamp(last)).days < config.FF_REFRESH_DAYS:
        return []
    try:
        store.write_csv(path, data.fetch_factors())
        store.write_json(stamp, {"on": time.strftime("%Y-%m-%d")})
        return []
    except Exception as exc:
        return [f"Fama-French factors: {exc}"]
