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

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import bars, config, store, web

log = logging.getLogger(__name__)

OVERLAP_DAYS = 45      # an update asks for this much again, to chain on and to see late corrections
SYMBOLS = 100          # Alpaca symbols per request
QUOTE_SYMBOLS = 25     # the same for quotes, of which there are thousands a second
CENTS = 0.01           # Alpaca rounds adjusted prices to cents
PAYOUT_GAP_DAYS = 45   # with_missed_payouts: a stock paying quarterly has no other payout this close
LARGE_PAYOUT = 0.05
# One call of minutes() works for at most this many minutes; what was stored by then is kept and the
# next call goes on from there. So a slow source never holds up the rest of the nightly collection.
# Here and not in config.py, whose settings are part of every backtest's fingerprint.
MINUTES_BUDGET = 10.0


# --------------------------------------------------------------------------- #
# daily closes
# --------------------------------------------------------------------------- #
def daily(root: Path, group: str, tickers: list[str], end: pd.Timestamp, fetch=None, check=None) -> list[str]:
    """Yahoo daily closes (``group`` "nyse", "crypto" or an index's stocks) through session ``end``.

    Stocks and ETFs are checked against Alpaca, a second source, for payouts Yahoo missed
    (:func:`with_missed_payouts`). While Alpaca cannot be asked, only the last days are updated, so
    the payouts found earlier stay.
    """
    if not tickers:
        return []
    from engine import alpaca, yahoo

    tickers = sorted(set(tickers))
    index = group not in ("nyse", "crypto")
    first = pd.Timestamp(config.UNIVERSE_DATA_START if index else config.DATA_START)
    name = {t: t.replace(".", "-") if index else t for t in tickers}      # Yahoo's BRK-B
    got = (fetch or yahoo.fetch)(sorted(name.values()), first)
    problems, second = [], {}
    listed = [t for t in tickers if group != "crypto" and alpaca.is_listed(t)]
    try:
        check = check or (alpaca.http_fetch() if fetch is None and listed else None)
        second = _second_source(check, listed, end) if check else {}
    except alpaca.AlpacaError as exc:
        problems.append(f"not checked for missed payouts: {exc}")
        second = None
    for t in tickers:
        if name[t] not in got:
            problems.append(f"{t}: Yahoo returned no prices")
            continue
        close, adj = got[name[t]]["close"], got[name[t]]["adj"]
        if second is None and t in listed and store.daily_path(root, group, t).exists():
            adj = adj[adj.index > end - pd.Timedelta(days=OVERLAP_DAYS)]
        elif second and t in second:
            adj = with_missed_payouts(close, adj, *second[t])
        if "high" in got[name[t]]:
            bars.add(root, group, t, got[name[t]], end, in_dollars=group == "crypto")
        # Only exchange-listed prices can have an unapplied split; indices and coins really move that much.
        problems += _merge(root, group, t, close, adj, end, splits=group != "crypto" and not t.startswith("^"))
    return problems


def _from_alpaca(ask, tickers: list[str]) -> dict:
    """``ask(symbols)`` with Alpaca's names (BRK.B), its answer {symbol: ...} under ours (BRK-B)."""
    from engine import alpaca

    names = {alpaca.symbol(t): t for t in tickers}
    return {names[s]: got for s, got in ask(list(names)).items()}


def _second_source(fetch, tickers: list[str], end: pd.Timestamp) -> dict[str, tuple[pd.Series, pd.Series]]:
    """{ticker: (closes as traded, closes adjusted for everything)} from Alpaca, their whole history."""
    from engine import alpaca

    names = {alpaca.symbol(t): t for t in tickers}
    first, out = pd.Timestamp(config.UNIVERSE_DATA_START), {}
    batches = [list(names)[k:k + SYMBOLS] for k in range(0, len(names), SYMBOLS)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        raws, fulls = (pool.map(lambda b, a=a: alpaca.fetch_closes(fetch, b, first, end, a), batches) for a in ("raw", "all"))
        for batch, raw, full in zip(batches, raws, fulls):
            out |= {names[s]: (raw[s], full[s]) for s in batch if len(full[s])}
    return out


def with_missed_payouts(close: pd.Series, adj: pd.Series, raw: pd.Series, full: pd.Series) -> pd.Series:
    """``adj`` (Yahoo) with the dividends and spin-offs that only Alpaca (``raw``, ``full``) knows.

    Where both sources saw the same traded move but Alpaca's holder earned more, one of them is
    wrong about a payout. Alpaca is too now and then: it counts some payouts twice and gives some to
    the ticker's former owner. So its payout is believed only if neither source has another one
    within PAYOUT_GAP_DAYS, or if it is large and visible in the price: with it, the day's return is
    smaller than without. An ordinary price move never comes with a large payout by chance.
    """
    days = adj.index.intersection(close.index).intersection(raw.index).intersection(full.index)
    if len(days) < 2:
        return adj
    traded, total, traded2, total2 = (np.log(s[days].where(s[days] > 0)).diff() for s in (close, adj, raw, full))
    cents = 2.0 * CENTS / close[days]                     # Alpaca rounds adjusted prices to cents
    extra = total2 - total
    missed = ((traded - traded2).abs() < 0.002) & (extra > 0.002 + cents)
    yahoo_paid = (total - traded) > 0.0002
    paid = days[(yahoo_paid | ((total2 - traded2) > 0.0005 + cents)).to_numpy()]
    gap = pd.Timedelta(days=PAYOUT_GAP_DAYS)
    alone = pd.Series([not yahoo_paid[d] and ((paid >= d - gap) & (paid <= d + gap)).sum() == 1 for d in days[missed]],
                      index=days[missed], dtype=bool).reindex(days, fill_value=False)
    visible = (extra > LARGE_PAYOUT) & (total2.abs() < total.abs())
    gain = extra.where(missed & (alone | visible), 0.0).cumsum()
    return adj * np.exp(gain).reindex(adj.index).ffill().fillna(1.0)


def _merge(root: Path, group: str, ticker: str, close: pd.Series, adj: pd.Series, end: pd.Timestamp,
           tick: float = 0.0, splits: bool = True) -> list[str]:
    old = store.read_daily(root, group, ticker)
    rows, note = store.merge_daily(old, close, adj, end, tick, splits)
    if len(rows) and (old is None or not rows.equals(old)):
        store.write_csv(store.daily_path(root, group, ticker), rows)
    if note:
        log.info("%s: %s", ticker, note)
    return [] if len(rows) else [f"{ticker}: no prices through {end:%Y-%m-%d}"]


def universe(root: Path, name: str, end: pd.Timestamp, fetch=None, yahoo_fetch=None) -> list[str]:
    """The membership sources of index ``name`` and the closes of every stock that was ever a member,
    through NYSE session ``end``.

    Today's members come from Yahoo, checked like every other stock (:func:`daily`): it gets spin-offs
    and mergers right. Yahoo forgets a company that is gone, so a stock that left the index goes on
    with Alpaca's prices, asked for as of its last day in it (tickers change hands).
    """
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
    problems += daily(root, group, uni.members_today(members), end, yahoo_fetch, fetch)
    index_path = root / "daily" / group / "index.json"
    done = store.read_json(index_path)
    todo = uni.wanted_prices(members, done, end)
    try:
        fetch = fetch or (alpaca.http_fetch() if todo else None)
    except alpaca.AlpacaError as exc:
        return problems + [str(exc)]
    first = pd.Timestamp(config.UNIVERSE_DATA_START)
    for asof, tickers in todo.items():
        # What is stored already goes on from its last days; a stock never seen gets its whole history.
        starts: dict[pd.Timestamp, list[str]] = {}
        for t in tickers:
            old = store.read_daily(root, group, t)
            since = first if old is None or not len(old) else max(first, old.index[-1] - pd.Timedelta(days=OVERLAP_DAYS))
            starts.setdefault(since, []).append(t)
        for start, names in starts.items():
            for k in range(0, len(names), SYMBOLS):
                batch = names[k:k + SYMBOLS]
                try:
                    raw, adj = (alpaca.fetch_closes(fetch, batch, start, end, a, asof) for a in ("raw", "all"))
                except alpaca.AlpacaError as exc:
                    problems.append(f"{name}: {exc}")
                    continue
                for t in batch:
                    if len(adj[t]):
                        _merge(root, group, t, raw[t], _until_renamed(raw[t], adj[t], asof), end, CENTS)
                    done[t] = {"asof": asof, "end": f"{end:%Y-%m-%d}"}
                store.write_json(index_path, done)
    return problems + _bars_of_leavers(root, group, done, end, fetch)


def _bars_of_leavers(root: Path, group: str, done: dict[str, dict], end: pd.Timestamp, fetch=None) -> list[str]:
    """Daily bars (engine/bars.py) of the stocks that left the index, from Alpaca: the days after the last one
    stored, as far as their closes go."""
    from engine import alpaca

    first, todo = pd.Timestamp(config.UNIVERSE_DATA_START), {}
    for t, info in done.items():
        closes, have = store.read_daily(root, group, t), bars.read(root, group, t)
        if closes is not None and len(closes) and (have is None or have.index[-1] < closes.index[-1]):
            since = first if have is None else have.index[-1]
            todo.setdefault((info["asof"], since), []).append((t, closes.index[-1]))
    try:
        fetch = fetch or (alpaca.http_fetch() if todo else None)
        for (asof, since), mine in todo.items():
            for k in range(0, len(mine), SYMBOLS):
                batch = dict(mine[k:k + SYMBOLS])
                got = alpaca.fetch_bars(fetch, list(batch), since, end, asof)
                for t, last in batch.items():
                    if t in got and len(got[t]):
                        bars.add(root, group, t, got[t], min(end, last))
    except alpaca.AlpacaError as exc:
        return [f"daily bars of former members: {exc}"]
    return []


def _until_renamed(raw: pd.Series, adj: pd.Series, asof: str) -> pd.Series:
    """``adj`` up to the day a company that left the index (on ``asof``) turned into another one.

    When a company splits up and goes on under a new ticker (UTX -> RTX), the old ticker's last price
    is followed by a wrong one: its adjusted return is far below the traded one, which no payout can
    do. A position still held is then closed at the last good price (engine/backtest.py).
    """
    wrong = adj.index[((adj.pct_change() - raw.reindex(adj.index).pct_change()) < -0.1).to_numpy() & (adj.index > asof)]
    return adj[adj.index < wrong[0]] if len(wrong) else adj


# --------------------------------------------------------------------------- #
# bid-ask spreads
# --------------------------------------------------------------------------- #
def spreads(root: Path, tickers: list[str], fetch=None) -> list[str]:
    """Measure half the bid-ask spread of the stocks and ETFs in ``tickers`` that have none stored:
    the median over the moments config.SPREAD_TIMES. A ticker without any quote is stored too, so it
    is not asked for again."""
    from engine import alpaca

    known = store.read_spreads(root)
    todo = sorted(t for t in set(tickers) if t not in known and alpaca.is_listed(t))
    if not todo:
        return []
    problems = []
    try:
        fetch = fetch or alpaca.http_fetch()
    except alpaca.AlpacaError as exc:
        return [f"bid-ask spreads: {exc}"]
    for k in range(0, len(todo), QUOTE_SYMBOLS):
        names = {alpaca.symbol(t): t for t in todo[k:k + QUOTE_SYMBOLS]}
        try:
            seen = [alpaca.fetch_half_spreads(fetch, list(names), pd.Timestamp(at), config.SPREAD_SECONDS)
                    for at in config.SPREAD_TIMES]
        except alpaca.AlpacaError as exc:
            problems.append(f"bid-ask spreads: {exc}")
            continue
        found = {t: [x[s] for x in seen if s in x] for s, t in names.items()}
        store.add_spreads(root, {t: (float(np.median(v)) if v else float("nan"), len(v)) for t, v in found.items()})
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

    The new days of tickers that are up to date come first, then missing history, for at most
    MINUTES_BUDGET minutes. A ticker whose download failed is not asked for again: its later chunks
    could not be stored without leaving a hole. (Without these limits a paper on nine currency pairs
    hung a pipeline run for hours while Dukascopy refused most requests, 2026-12-25.)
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
    problems = []
    if group == "stocks":                   # one malformed ticker would make Alpaca refuse the whole batch
        problems = [f"{t}: not a US stock or ETF" for t in tickers if not source.is_listed(t)]
        tickers = [t for t in tickers if source.is_listed(t)]
        problems += stock_factors(root, tickers, end, fetch)
    state = store.minute_state(root, group)
    month = pd.Period(end, "M").start_time
    jobs = []                               # (tickers, first day, last day), in order for each ticker
    groups: dict[tuple[bool, pd.Timestamp], list[str]] = {}
    for t in tickers:
        behind = False
        since = state[t] + pd.Timedelta(days=1) if t in state else first
        if since < month or not by_day:     # history: one ticker at a time
            jobs += [([t], lo, hi) for lo, hi in _chunks(since, end if not by_day else month - pd.Timedelta(days=1), freq)]
            since, behind = month if by_day else end + pd.Timedelta(days=1), True
        if since <= end:                    # the running month: every ticker at once
            groups.setdefault((behind, since), []).append(t)
    fresh, after = ([(names, since, end) for (behind, since), names in groups.items() if behind == b] for b in (False, True))
    broken: set[str] = set()
    failed: set[str] = set()                # the same, known to the workers at once
    deadline = time.monotonic() + MINUTES_BUDGET * 60

    def timed(*args, **kwargs):
        if time.monotonic() >= deadline:
            raise TimeoutError(f"minute download stopped after {MINUTES_BUDGET:g} minutes; the next try goes on from there")
        return fetch(*args, **kwargs)

    def load(names: list[str], lo: pd.Timestamp, hi: pd.Timestamp) -> dict[str, pd.DataFrame] | None:
        if failed.issuperset(names):
            return None
        try:
            if group == "stocks":
                return _from_alpaca(lambda b: source.fetch_minutes(timed, b, lo, hi), names)
            return source.fetch_minutes(timed, names, lo, hi)
        except Exception:
            failed.update(names)
            raise

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for part, daily_file in ((fresh, by_day), (jobs, False), (after, by_day)):
            waiting = deque((names, lo, hi, pool.submit(load, names, lo, hi))
                            for names, lo, hi in part)
            while waiting:                  # let go of each answer once stored: together they are gigabytes
                names, lo, hi, future = waiting.popleft()
                try:
                    bars = future.result()
                except Exception as exc:
                    problems.append(f"{', '.join(names)}: {exc}")
                    broken.update(names)
                    continue
                if bars is None:            # given up on; the problem is noted already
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
    back without a single minute is not stored (the source was late): the next run asks again.
    For currencies that holds for every weekday, however old: a busy Dukascopy says "not found"
    for days it does have."""
    from engine import dukascopy

    def day_of(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
        starts = index - pd.Timedelta(minutes=1)
        if group == "forex":                # stored in New York time, asked for by UTC day
            starts = starts.tz_localize(dukascopy.ET, ambiguous=True, nonexistent="shift_forward").tz_convert("UTC").tz_localize(None)
        return starts.normalize()

    out: dict[pd.Timestamp, dict[str, pd.DataFrame]] = {}
    for t, b in bars.items():
        through = hi
        if group == "stocks":
            days = store.read_daily_factors(root, t)
            days = days.index[(days.index >= lo) & (days.index <= hi)] if days is not None else pd.DatetimeIndex([])
        elif group == "crypto":
            days = pd.date_range(lo, hi, freq="D")
        else:
            days = pd.date_range(lo, hi, freq="B")
            days = days[~days.strftime("%m-%d").isin(["01-01", "12-25"])]
        if group != "forex":
            days = days[days > end - pd.Timedelta(days=7)]
        empty = days[~days.isin(day_of(b.index))]
        if len(empty):
            through = empty[0] - pd.Timedelta(days=1)
            b = b[day_of(b.index) <= through]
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
                raw, split, full = (_from_alpaca(lambda b, a=a: alpaca.fetch_closes(fetch, b, start, end, a), batch)
                                    for a in ("raw", "split", "all"))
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
