"""Run every strategy and write results/*.json (the format is docs/RESULTS_FORMAT.md).

Pipeline used by both run.py and track.py::

    entries = loader.discover()
    market  = data.load_market(required_tickers(entries))
    runs    = run_library(entries, market)          # validate + backtest each strategy
    write_results(runs, market)                     # index / strategies / returns / correlation

A strategy that fails validation or raises during the backtest gets status
"failed" with the error text; the others still run. ``not_replicable``
strategies get stub files (or status "failed" if their meta.json is invalid). If you change any output field, update
docs/RESULTS_FORMAT.md and site/src/lib/data.ts too.

Crypto strategies (24/7 calendar) keep their own daily series, are annualised
with 365 days and compared with config.CRYPTO_BENCHMARK_ID (bitcoin buy and
hold); forex strategies (weekdays) with 260 days and config.FOREX_BENCHMARK_ID
(the dollar basket). Wherever strategies are put side by side on one date axis
(correlation, returns.json for the portfolio page, the factor regression), their
returns are compounded into NYSE sessions first (metrics.to_sessions).
"""
from __future__ import annotations

import hashlib
import json
import logging
import math
import sys
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from engine import backtest as bt
from engine import calendar as cal
from engine import config, ledger, metrics
from engine.data import MarketData
from engine.loader import StrategyEntry
from engine.validate import validate, validate_meta_only

INDEX_PAPER_KEYS = ["title", "authors", "year", "journal", "url"]
INDEX_BACKTEST_KEYS = ["cagr", "vol", "sharpe", "max_drawdown", "total_return"]

# The last run_library with a cache: backtests reused, rerun, and why they reran (counts by the
# first part of the key that changed: new, engine, data, code, meta). Shown in results/index.json.
LAST_REUSE: dict = {}


@dataclass
class StrategyRun:
    """Outcome of validating and backtesting one strategy."""

    entry: StrategyEntry
    status: str                        # active | not_replicable | failed | retired
    error: str | None
    validation: dict | None
    result: bt.BacktestResult | None
    cost_bps: float
    strategy_cls: type | None = None   # the validated Strategy class (None unless the backtest ran)

    @property
    def id(self) -> str:
        return self.entry.id

    @property
    def ok(self) -> bool:
        """True if a backtest result exists."""
        return self.result is not None

    @property
    def calendar(self) -> str:
        """"crypto" / "forex" for a universe of crypto / currency pairs, else "nyse" (from meta.instruments)."""
        return calendar_of_meta(self.entry.meta)


def calendar_of_meta(meta: dict | None) -> str:
    """Calendar of a strategy from its meta.instruments ("nyse" if empty or mixed; validation flags mixing)."""
    try:
        return cal.calendar_of((meta or {}).get("instruments") or [])
    except ValueError:
        return cal.NYSE


# --------------------------------------------------------------------------- #
# running
# --------------------------------------------------------------------------- #
def required_tickers(entries: list[StrategyEntry]) -> list[str]:
    """Union of meta.instruments over strategies that have code (validation checks they match the code)."""
    out: set[str] = set()
    for e in entries:
        if e.meta and e.code is not None and e.status != "not_replicable":
            out.update(e.meta.get("instruments") or [])
    return sorted(out)


def required_intraday_tickers(entries: list[StrategyEntry]) -> list[str]:
    """Instruments of intraday strategies (meta.rebalance "I"), which also need minute data (Alpaca / Coinbase)."""
    out: set[str] = set()
    for e in entries:
        if e.meta and e.code is not None and e.status != "not_replicable" and e.meta.get("rebalance") == "I":
            out.update(e.meta.get("instruments") or [])
    return sorted(out)


def run_one(entry: StrategyEntry, market: MarketData | None) -> StrategyRun:
    """Validate and backtest one strategy. Never raises; failures become status 'failed'."""
    meta = entry.meta or {}
    cost = meta.get("cost_bps")
    cost_bps = float(config.CALENDARS[calendar_of_meta(meta)]["cost_bps"] if cost is None else cost)
    if entry.meta is None:
        return StrategyRun(entry, "failed", entry.meta_error, None, None, cost_bps)
    if entry.status == "not_replicable":
        report = validate_meta_only(entry)
        if not report["passed"]:
            return StrategyRun(entry, "failed", f"meta.json invalid: {report['checks'][0]['detail']}",
                               report, None, cost_bps)
        return StrategyRun(entry, "not_replicable", None, report, None, cost_bps)
    try:
        report, cls = validate(entry, market)
    except Exception as exc:  # a bug in validation itself should not stop the run
        return StrategyRun(entry, "failed", f"validation crashed: {type(exc).__name__}: {exc}", None, None, cost_bps)
    if not report["passed"]:
        bad = [f"{c['name']}: {c['detail']}" for c in report["checks"]
               if not c["passed"] and not c["detail"].startswith("skipped")]
        return StrategyRun(entry, "failed", "validation failed. " + " | ".join(bad), report, None, cost_bps)
    try:
        result = bt.run_backtest(cls(), market, cost_bps=cost_bps)
    except bt.StrategyError as exc:
        return StrategyRun(entry, "failed", f"backtest failed: {exc}", report, None, cost_bps)
    except Exception as exc:
        tb = traceback.format_exc(limit=3)
        return StrategyRun(entry, "failed", f"backtest crashed: {type(exc).__name__}: {exc}\n{tb}", report, None, cost_bps)
    status = entry.status if entry.status in ("retired", "failed") else "active"
    return StrategyRun(entry, status, None, report, result, cost_bps, cls)


BENCHMARK_IDS = (config.BENCHMARK_ID, config.CRYPTO_BENCHMARK_ID, config.FOREX_BENCHMARK_ID)


def run_library(entries: list[StrategyEntry], market: MarketData | None,
                cache_dir: Path | None = None, workers: int | None = None) -> list[StrategyRun]:
    """run_one for every entry, benchmarks first (order otherwise preserved).

    With ``cache_dir`` (config.RUNS_CACHE_DIR in run.py and track.py), a strategy's finished
    run is kept there and reused while nothing it depends on has changed: its strategy.py
    and meta.json, the engine's code, the Python packages and the market data it can read
    (:class:`MarketHasher`: the shared calendar data plus its own instruments' series, so a
    new strategy with a new ticker does not make the whole library run again). Validation checks that strategies are deterministic, so
    a reused run is exactly the run that would be computed. The pipeline rebuilds results/
    after each batch of papers on the same data: only the new strategies run again.

    The runs still to compute are spread over ``workers`` processes (default: up to
    config.RUN_WORKERS for a library of 20 or more), so the daily run keeps up as the
    library grows.
    """
    ordered = sorted(entries, key=lambda e: e.id not in BENCHMARK_IDS)
    if workers is None:
        workers = config.RUN_WORKERS if len(ordered) >= 20 else 1
    LAST_REUSE.clear()
    if cache_dir is None:
        return _run_many(ordered, market, workers)
    import pickle

    from engine.loader import load_strategy_class

    engines = {False: _engine_fingerprint(False), True: _engine_fingerprint(True)}
    seen_data = MarketHasher(market)
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    keys, parts, out = {}, {}, {}
    previous: dict[str, bt.BacktestResult] = {}
    full_of: dict[str, pd.Timestamp] = {}       # extended runs: the date of their last full run
    by_id = {e.id: e for e in ordered}
    reasons: dict[str, int] = {}
    for e in ordered:
        # What the key is made of, kept with the run so the next run can say why it reran.
        intraday = bool(e.meta) and e.meta.get("rebalance") == "I"
        parts[e.id] = {"engine": engines[intraday], "data": seen_data.strategy(e), "code": str(e.code_hash),
                       "meta": json.dumps(e.meta, sort_keys=True, default=str) + str(e.meta_error)}
        keys[e.id] = hashlib.sha256("|".join([e.id] + list(parts[e.id].values())).encode()).hexdigest()
        reason = "new"
        try:
            with open(cache_dir / f"{e.id}.pkl", "rb") as fh:
                stored = pickle.load(fh)
            if stored.get("key") == keys[e.id]:
                run = StrategyRun(e, **stored["run"])
                if run.result is not None:
                    run.strategy_cls = load_strategy_class(e)
                out[e.id] = run
                continue
            old = stored.get("parts") or {}
            reason = next((k for k in parts[e.id] if old.get(k) != parts[e.id][k]), "other") if old else "older format"
            # Only new sessions since (engine, code and meta the same, the old data unchanged):
            # carry the stored backtest on instead of running it again (bt.extend_backtest).
            res = stored["run"].get("result")
            full = pd.Timestamp(stored.get("full") or (res.state["date"] if getattr(res, "state", None) else 0))
            if (reason == "data" and old.get("code") == parts[e.id]["code"] and old.get("meta") == parts[e.id]["meta"]
                    and res is not None and getattr(res, "state", None) and stored.get("prefix")
                    and not _full_rerun_due(e.id, full, market)
                    and seen_data.prefix(e, res.state["date"]) == stored["prefix"]):
                previous[e.id] = res
                full_of[e.id] = full
                reason = "new sessions (extended)"
        except FileNotFoundError:
            pass
        except Exception:      # stale or unreadable: run it again
            reason = "unreadable"
        reasons[reason] = reasons.get(reason, 0) + 1
    todo = [e for e in ordered if e.id not in out]
    LAST_REUSE.update({"reused": len(out), "rerun": len(todo) - len(previous), "extended": len(previous),
                       "why": dict(sorted(reasons.items()))})

    def store(run: StrategyRun) -> None:
        """Keep a finished run as soon as it is done, so a run cut short still saves its progress."""
        path = cache_dir / f"{run.id}.pkl"
        keep = {"status": run.status, "error": run.error, "validation": run.validation,
                "result": run.result, "cost_bps": run.cost_bps}
        state = getattr(run.result, "state", None)
        try:
            prefix = seen_data.prefix(by_id[run.id], state["date"]) if state else None
            full = full_of.get(run.id, state["date"] if state else None)
            with open(path, "wb") as fh:
                pickle.dump({"key": keys[run.id], "parts": parts[run.id], "prefix": prefix, "full": full,
                             "run": keep}, fh, protocol=pickle.HIGHEST_PROTOCOL)
        except Exception:
            path.unlink(missing_ok=True)

    for run in _run_many(todo, market, workers, on_done=store, previous=previous):
        out[run.id] = run
    for p in cache_dir.glob("*.pkl"):          # strategies that no longer exist
        if p.stem not in keys:
            p.unlink(missing_ok=True)
    return [out[e.id] for e in ordered]


def _full_rerun_due(sid: str, full: pd.Timestamp, market: MarketData | None) -> bool:
    """True when strategy ``sid``, last run in full through ``full``, is due a full rerun: every
    config.EXTEND_FULL_DAYS to twice that (spread by id, so the library's reruns do not fall on
    one day). Extensions skip dividend rescaling (MarketHasher._prices); this keeps a rule on
    price levels in step with a full run."""
    if market is None:
        return True
    days = config.EXTEND_FULL_DAYS
    limit = days + int(hashlib.sha256(sid.encode()).hexdigest()[:8], 16) % max(days, 1)
    return (pd.Timestamp(market.end) - full).days >= limit


# Worker processes of _run_many: the market and entries, set once per process.
_WORKER: dict = {}


def extend_one(entry: StrategyEntry, market: MarketData | None, previous: bt.BacktestResult) -> StrategyRun:
    """Like run_one, but the backtest carries ``previous`` on over the new sessions
    (bt.extend_backtest) instead of starting again from 2018. Validation runs in full, as in
    run_one. Falls back to run_one whenever the extension is not possible."""
    meta = entry.meta or {}
    cost = meta.get("cost_bps")
    cost_bps = float(config.CALENDARS[calendar_of_meta(meta)]["cost_bps"] if cost is None else cost)
    if entry.meta is None or entry.status == "not_replicable" or market is None:
        return run_one(entry, market)
    try:
        report, cls = validate(entry, market)
    except Exception:
        return run_one(entry, market)
    if not report["passed"]:
        return run_one(entry, market)        # reports the failure exactly as a full run does
    try:
        result = bt.extend_backtest(cls(), market, previous, cost_bps)
    except bt.StrategyError as exc:
        return StrategyRun(entry, "failed", f"backtest failed: {exc}", report, None, cost_bps)
    except Exception:
        return run_one(entry, market)
    if result is None:
        return run_one(entry, market)
    status = entry.status if entry.status in ("retired", "failed") else "active"
    return StrategyRun(entry, status, None, report, result, cost_bps, cls)


def _run(entry: StrategyEntry, market: MarketData | None, previous: bt.BacktestResult | None) -> StrategyRun:
    return run_one(entry, market) if previous is None else extend_one(entry, market, previous)


def _worker_init(market: MarketData | None, entries: list[StrategyEntry], previous: dict | None = None) -> None:
    _WORKER["market"], _WORKER["entries"], _WORKER["previous"] = market, entries, previous or {}


def _worker_run(i: int) -> tuple:
    e = _WORKER["entries"][i]
    run = _run(e, _WORKER["market"], _WORKER["previous"].get(e.id))
    return run.status, run.error, run.validation, run.result, run.cost_bps


def _run_many(entries: list[StrategyEntry], market: MarketData | None, workers: int,
              on_done: Callable[[StrategyRun], None] | None = None,
              previous: dict[str, bt.BacktestResult] | None = None) -> list[StrategyRun]:
    """run_one for each entry (extend_one where ``previous`` holds its last backtest), in
    ``workers`` processes when that is more than 1.

    ``on_done`` is called with each run as soon as it is finished (run_library's cache).

    A worker that dies (or anything else going wrong with the processes) leaves the
    remaining strategies to be run here, one by one: never a lost or wrong result.

    On Linux (GitHub Actions) the workers are forked, so they share this process's copy of
    the market instead of each receiving their own: the minute data of the intraday
    strategies runs to gigabytes, and four copies of it ran the 16 GB runner out of memory
    (2026-12-09/11). Elsewhere (Windows) each worker gets a copy, which is fine locally.
    """
    def finished(run: StrategyRun) -> StrategyRun:
        if on_done is not None:
            on_done(run)
        return run

    previous = previous or {}
    if workers <= 1 or len(entries) <= 1:
        return [finished(_run(e, market, previous.get(e.id))) for e in entries]
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor

    from engine.loader import load_strategy_class

    done: list[StrategyRun | None] = [None] * len(entries)
    if sys.platform.startswith("linux"):
        _worker_init(market, entries, previous)          # inherited by the forked workers, not copied
        pool_args = {"mp_context": mp.get_context("fork")}
    else:
        pool_args = {"initializer": _worker_init, "initargs": (market, entries, previous)}
    try:
        with ProcessPoolExecutor(max_workers=min(workers, len(entries)), **pool_args) as pool:
            for i, fields in enumerate(pool.map(_worker_run, range(len(entries)))):
                run = StrategyRun(entries[i], *fields)
                if run.result is not None:
                    run.strategy_cls = load_strategy_class(entries[i])
                done[i] = finished(run)
    except Exception as exc:
        left = sum(r is None for r in done)
        logging.getLogger(__name__).warning("parallel backtests stopped (%s: %s); running the %d left one by one",
                                            type(exc).__name__, exc, left)
    finally:
        _WORKER.clear()
    return [r if r is not None else finished(_run(e, market, previous.get(e.id))) for r, e in zip(done, entries)]


# Engine modules whose changes reach a backtest only through the market data they load, which
# each strategy's data fingerprint already covers (MarketHasher), or not at all (ledger, metrics:
# after the backtest). A fix in one of them no longer reruns the whole library: the forex fix of
# 2026-12-21 reran all 945 backtests twice (about 4 hours each). The minute-data loaders and
# engine/intraday.py still count for intraday strategies, whose minute data is hashed only in part.
# universe.py loads index membership and prices (hashed); backtest.py uses only its name helpers
# (is_universe, split_universe): a change to those must change backtest.py or config.py too.
_DATA_ONLY_MODULES = {"forex.py", "futures.py", "dukascopy.py", "coinbase.py", "alpaca.py", "universe.py",
                      "ledger.py", "metrics.py"}
_INTRADAY_MODULES = {"intraday.py", "alpaca.py", "coinbase.py", "dukascopy.py"}


def _engine_fingerprint(intraday: bool = False) -> str:
    """Hash of the engine code a backtest runs, the meta.json schema and the versions of Python
    and the numeric packages (``intraday``: for an intraday strategy, see _INTRADAY_MODULES).

    Python counts by major.minor only: GitHub's machines carry different patch releases
    (3.14.10 / 3.14.11), which do not change results but made daily #52 rerun everything.
    """
    py = f"{sys.version_info.major}.{sys.version_info.minor}"
    h = hashlib.sha256(f"{py}|{pd.__version__}|{np.__version__}".encode())
    skip = (_DATA_ONLY_MODULES - _INTRADAY_MODULES) if intraday else (_DATA_ONLY_MODULES | {"intraday.py"})
    files = [p for p in sorted(Path(__file__).resolve().parent.glob("*.py")) if p.name not in skip]
    for p in files + sorted(Path(config.SCHEMA_DIR).glob("*.json")):
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def _add(h, obj) -> None:
    """Feed ``obj`` (frame, series, array or anything with a stable repr) into the hash ``h``."""
    if obj is None:
        h.update(b"<none>")
    elif isinstance(obj, pd.DataFrame):
        h.update(repr(list(obj.columns)).encode())
        h.update(pd.util.hash_pandas_object(obj, index=True).to_numpy().tobytes())
    elif isinstance(obj, pd.Series):
        h.update(repr(obj.name).encode())
        h.update(pd.util.hash_pandas_object(obj, index=True).to_numpy().tobytes())
    elif isinstance(obj, pd.Index):
        h.update(pd.util.hash_pandas_object(obj.to_series(), index=False).to_numpy().tobytes())
    elif isinstance(obj, np.ndarray):
        h.update(np.ascontiguousarray(obj).tobytes())
    else:
        h.update(repr(obj).encode())


class MarketHasher:
    """Fingerprints of the market data each strategy can read (run_library's cache keys).

    A strategy's validation and backtest read one market (``market.for_universe``): the
    NYSE one, a crypto / forex / futures companion, or an index universe's market. Its
    fingerprint covers, from that market only: its calendar, last session, sessions, cash
    rate, factors and data errors; its instruments' prices, carry and rolls (an index
    universe: the market's whole price and membership tables); and, for an intraday
    strategy only, the minute-data sessions and its instruments' minute bars. So a new
    ticker, a new crypto day or a forex update leaves every other strategy's key as it was
    (daily #48, 2026-12-16, reran most of the library when another market moved).
    Hashes are computed once per run.
    """

    def __init__(self, market: MarketData | None) -> None:
        self.market = market
        self._memo: dict[tuple, tuple[object, str]] = {}   # keeps the object, so its id is never reused
        self.upto: pd.Timestamp | None = None               # set only inside prefix()

    def _once(self, kind: str, obj, extra, make) -> str:
        key = (kind, id(obj), extra, self.upto)
        if key not in self._memo:
            self._memo[key] = (obj, make())
        return self._memo[key][1]

    def _cut(self, obj):
        """``obj`` up to and including ``self.upto`` when it is a dated series or frame (prefix())."""
        if self.upto is None or obj is None:
            return obj
        if isinstance(obj, (pd.Series, pd.DataFrame)) and isinstance(obj.index, pd.DatetimeIndex):
            return obj.loc[:self.upto]
        if isinstance(obj, pd.DatetimeIndex):
            return obj[obj <= self.upto]
        return obj

    def _base(self, m: MarketData) -> str:
        """What every strategy on market ``m`` reads (in prefix(): without the data's end)."""
        def make() -> str:
            h = hashlib.sha256()
            ends = (m.end, m.clock_end) if self.upto is None else ()
            for x in (m.calendar, *ends, m.prices.index, m.cal, m.rf, m.factors,
                      m.carry_error, m.data_error, sorted(m.universes)):
                _add(h, self._cut(x))
            return h.hexdigest()
        return self._once("base", m, None, make)

    def _minutes(self, m: MarketData) -> str:
        """The minute-data grid of market ``m`` (intraday strategies only)."""
        def make() -> str:
            h = hashlib.sha256()
            if m.intraday is not None:
                _add(h, self._cut(m.intraday.sessions))
                _add(h, m.intraday.continuous)
            else:
                _add(h, None)
            return h.hexdigest()
        return self._once("minutes", m, None, make)

    def _prices(self, prices):
        """``prices`` as hashed: in prefix(), where each price is missing and the daily returns
        (rounded to 10 decimals) up to ``upto``, not the price levels. A dividend or split
        rescales every adjusted close before it by one factor, which leaves the returns as they
        were; with the levels, one dividend among the S&P 500's stocks (most days have one)
        reran every S&P 500 backtest from 2018. A backtest reads prices through returns and
        ratios; a rule on price levels may differ in the last digits until the strategy's
        periodic full rerun (run_library, config.EXTEND_FULL_DAYS)."""
        if self.upto is None or prices is None:
            return prices
        cut = self._cut(prices)
        ret = cut.pct_change(fill_method=None).round(10)
        return (cut.notna(), ret)

    def _ticker(self, m: MarketData, t: str, minutes: bool) -> str:
        def make() -> str:
            h = hashlib.sha256(t.encode())
            if m.prices is not None and t in m.prices.columns:
                for x in self._prices(m.prices[t]) if self.upto is not None else (m.prices[t],):
                    _add(h, x)
            else:
                _add(h, None)
            for frame in (m.carry, m.rolls):
                _add(h, self._cut(frame[t]) if frame is not None and t in frame.columns else None)
            data = m.intraday
            if minutes and data is not None and t in data.raw:
                if self.upto is None:
                    _add(h, data.raw[t])
                    for f in data.factors.get(t, ()):
                        _add(h, np.asarray(f))
                else:
                    # the raw (unadjusted) minutes up to the close of session ``upto``, and the
                    # per-session adjustment factors as day-to-day ratios: a dividend multiplies
                    # every earlier factor by one number, which leaves the ratios unchanged
                    sess = data.sessions.loc[:self.upto]
                    raw = data.raw[t]
                    _add(h, raw.loc[:sess["close"].iloc[-1]] if len(sess) else raw.iloc[:0])
                    for f in data.factors.get(t, ()):
                        f = np.asarray(f, dtype=float)[:len(sess)]
                        with np.errstate(divide="ignore", invalid="ignore"):
                            _add(h, np.round(f[1:] / f[:-1], 10))
            else:
                _add(h, None)
            return h.hexdigest()
        return self._once("ticker", m, (t, minutes), make)

    def _whole(self, m: MarketData) -> str:
        def make() -> str:
            h = hashlib.sha256()
            if self.upto is None:
                parts = (m.prices, m.members)
            else:
                # up to ``upto`` a strategy reads only stocks that were members by then (plus its
                # plain tickers): a stock joining later must not fail the prefix through its
                # earlier prices
                members = self._cut(m.members)
                ever = members.columns[members.any(axis=0).to_numpy()]
                cols = [c for c in m.prices.columns if c in set(ever) or c not in m.members.columns]
                parts = (*self._prices(m.prices[cols]), members[ever])
            for x in (*parts, m.universe_key, m.carry, m.rolls):
                _add(h, self._cut(x))
            u = m.universes.get(m.universe_key[0]) if m.universe_key else None
            # notes are text only (one can name the latest session, "set to today's list on ..."):
            # left out of prefix(), or every new day would fail it
            notes = None if self.upto is not None else (u.notes if u is not None else None)
            for x in ((u.missing, u.counts, notes) if u is not None else (None, None, None)):
                _add(h, self._cut(x))
            return h.hexdigest()
        return self._once("whole", m, None, make)

    def strategy(self, entry: StrategyEntry) -> str:
        """The fingerprint of the data ``entry`` can read (the NYSE market's base if it reads none)."""
        if self.market is None:
            return "<no market>"
        meta = entry.meta or {}
        tickers = list(meta.get("instruments") or [])
        if entry.meta is None or entry.code is None or entry.status == "not_replicable" or not tickers:
            return self._base(self.market)
        try:
            m = self.market.for_universe(tickers)
        except Exception as exc:          # the run fails the same way; key on the reason
            return self._base(self.market) + f"|{type(exc).__name__}: {exc}"
        minutes = meta.get("rebalance") == "I"
        if m.members is not None:
            own = self._whole(m)
        else:
            own = "|".join(self._ticker(m, t, minutes) for t in sorted(set(tickers)))
        if minutes:
            own += "|" + self._minutes(m)
        return hashlib.sha256(f"{self._base(m)}|{m.calendar}|{own}".encode()).hexdigest()

    def prefix(self, entry: StrategyEntry, upto) -> str:
        """The fingerprint of the data ``entry`` can read up to and including session ``upto``,
        leaving out where the data ends: equal before and after new sessions arrive only if no
        earlier price, rate, roll, membership or calendar row changed (a dividend adjustment or a
        futures back-adjustment rewrites history). Then a backtest can be extended (bt.extend_backtest)."""
        self.upto = pd.Timestamp(upto)
        try:
            return "prefix|" + self.strategy(entry)
        finally:
            self.upto = None


def benchmark_for(run: StrategyRun, runs: list[StrategyRun]) -> StrategyRun | None:
    """The benchmark run a strategy is compared with: S&P 500 (NYSE), bitcoin (crypto) or the dollar basket (forex)."""
    bid = config.CALENDARS[run.calendar]["benchmark_id"]
    return next((r for r in runs if r.id == bid), None)


def on_sessions(run: StrategyRun, sessions: pd.DatetimeIndex) -> pd.Series:
    """The run's net returns on NYSE ``sessions`` (crypto days compounded into them)."""
    r = run.result.returns
    same = run.result.calendar in (cal.NYSE, cal.FUTURES)    # futures sessions are NYSE sessions
    return r.reindex(sessions) if same else metrics.to_sessions(r, sessions)


# --------------------------------------------------------------------------- #
# JSON helpers
# --------------------------------------------------------------------------- #
def tidy(obj):
    """Recursively make ``obj`` strict-JSON-safe: NaN/inf -> None, numpy -> python,
    floats rounded to 6 significant digits."""
    if isinstance(obj, dict):
        return {str(k): tidy(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [tidy(v) for v in obj]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        x = float(obj)
        return float(f"{x:.6g}") if math.isfinite(x) else None
    if isinstance(obj, pd.Timestamp):
        return f"{obj:%Y-%m-%d}"
    return obj


def write_json(path: Path, obj, indent: int | None = None) -> None:
    """Write strict JSON (allow_nan=False) with LF line endings."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(tidy(obj), allow_nan=False, indent=indent, ensure_ascii=False,
                      separators=None if indent else (",", ":"))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n")


def _dates(index) -> list[str]:
    return [f"{d:%Y-%m-%d}" for d in index]


# --------------------------------------------------------------------------- #
# per-strategy blocks
# --------------------------------------------------------------------------- #
def backtest_block(run: StrategyRun, market: MarketData, bench: StrategyRun | None,
                   trial_sharpes: list[float] | None) -> tuple[dict, dict]:
    """(backtest block, stats) for a run with a result. ``bench`` is its benchmark (see benchmark_for)."""
    res = run.result
    r = res.returns
    p = res.periods_per_year
    is_bench = bench is not None and run.id == bench.id
    b = bench.result.returns.reindex(r.index) if bench is not None and bench.ok else None
    stats = metrics.compute_stats(r, res.rf, res.holdings, res.trades, res.gross, b, trial_sharpes, p)
    bstats = None
    if b is not None and not is_bench:
        bres = bench.result
        bstats = metrics.compute_stats(b, res.rf, bres.holdings.reindex(r.index), bres.trades.reindex(r.index),
                                       bres.gross.reindex(r.index), b, None, p)
    ann = metrics.annual_returns(r)
    bann = metrics.annual_returns(b) if b is not None else None
    mon = metrics.monthly_returns(r)
    block = {
        "start": f"{r.index[0]:%Y-%m-%d}",
        "end": f"{r.index[-1]:%Y-%m-%d}",
        "start_note": res.start_note,
        "cost_bps": run.cost_bps,
        "calendar": res.calendar,
        "periods_per_year": p,
        "benchmark_id": bench.id if bench is not None else None,
        "stats": stats,
        "benchmark_stats": bstats,
        "equity": {"dates": _dates(r.index), "values": metrics.nav(r).tolist(),
                   "benchmark": metrics.nav(b).tolist() if b is not None else None},
        "drawdown": {"dates": _dates(r.index), "values": metrics.drawdown(r).tolist(),
                     "benchmark": metrics.drawdown(b).tolist() if b is not None else None},
        "annual_returns": [{"year": int(y), "return": v, "benchmark": (bann.get(y) if bann is not None else None)}
                           for y, v in ann.items()],
        "monthly_returns": [{"month": str(m), "return": v} for m, v in mon.items()],
    }
    return block, stats


def live_block(sid: str, registry: dict, market: MarketData, ledger_dir: Path, cost_bps: float,
               calendar: str = cal.NYSE) -> dict | None:
    """The ``live`` block from ledger/ (None if the strategy was never registered)."""
    reg = registry.get(sid)
    if reg is None:
        return None
    rows = ledger.read_rows(ledger_dir, sid)
    days = len(rows)
    out = {
        "start": reg["live_start"],
        "end": f"{rows.index[-1]:%Y-%m-%d}" if days else reg["live_start"],
        "version": int(reg["versions"][-1]["version"]),
        "versions": [{"version": int(v["version"]), "code_hash": v["code_hash"], "from": v["from"],
                      "settings": v.get("settings")} for v in reg["versions"]],
        "days": days,
        "stats": None,
        "total_return": float(rows["nav"].iloc[-1]) - 1.0 if days else None,
        "equity": {"dates": _dates(rows.index), "values": rows["nav"].astype(float).tolist()},
        "recent": [{"date": f"{d:%Y-%m-%d}", "version": int(x["version"]), "return": float(x["ret"]),
                    "nav": float(x["nav"])}
                   for d, x in rows.tail(30).iterrows()],
    }
    if days >= config.LIVE_MIN_DAYS_FOR_STATS:
        ret = rows["ret"].astype(float)
        cost = rows["cost"].astype(float)
        hold = pd.DataFrame([json.loads(w) for w in rows["weights"]], index=rows.index).fillna(0.0)
        trades = cost / (cost_bps / 1e4) if cost_bps > 0 else None
        spec = config.CALENDARS[calendar]
        bench_rows = ledger.read_rows(ledger_dir, spec["benchmark_id"])
        bench = bench_rows["ret"].astype(float) if len(bench_rows) else None
        out["stats"] = metrics.compute_stats(ret, market.rf, hold, trades, ret + cost, bench, None,
                                             int(spec["periods_per_year"]))
    return out


def last_rebalance(res: bt.BacktestResult) -> str | None:
    """Date of the last executed rebalance in the reported period, or None if there was none.

    That is the later of (a) the last session with a non-zero trade and (b) the
    execution session (decision + EXEC_LAG) of the last decision whose order has
    executed by the last session. (b) also counts a rebalance that traded nothing
    because the holdings were already on target. Since then the holdings have only
    drifted with prices.
    """
    idx = res.holdings.index
    if not len(idx):
        return None
    dates = list(res.trades.index[res.trades.abs() > 1e-12])
    for d in res.decisions:
        if d in idx:  # decisions before OOS_START execute before reporting starts
            k = idx.get_loc(d) + config.EXEC_LAG
            if k < len(idx):
                dates.append(idx[k])
    return f"{max(dates):%Y-%m-%d}" if dates else None


def current_weights(res: bt.BacktestResult) -> dict:
    """End-of-day holdings on the last session (non-zero weights only), plus ``last_rebalance``."""
    last = res.holdings.iloc[-1]
    w = {t: float(x) for t, x in last.items() if abs(x) > 1e-9}
    return {"date": f"{res.holdings.index[-1]:%Y-%m-%d}", "weights": w, "cash": 1.0 - float(last.sum()),
            "last_rebalance": last_rebalance(res)}


def correlation_block(runs: list[StrategyRun], sessions: pd.DatetimeIndex | None = None) -> tuple[dict, dict[str, int]]:
    """correlation.json content and {id: cluster number} for active runs.

    With ``sessions`` (the NYSE sessions), every series is put on them first, so
    crypto strategies (every day) are compared on the same dates as the others.
    """
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import squareform

    act = [r for r in runs if r.status == "active" and r.ok]
    ids = [r.id for r in act]
    method = ("Pearson correlation of daily net returns since OOS start, on NYSE sessions (crypto "
              "returns compounded into them); average-linkage clustering on 1 - correlation, cut at 1 - threshold")
    out = {"method": method, "threshold": config.CLUSTER_THRESHOLD, "ids": ids,
           "names": [r.entry.name for r in act], "matrix": [], "clusters": []}
    if not act:
        return out, {}
    if sessions is None:
        df = pd.DataFrame({r.id: r.result.returns for r in act})
    else:
        df = pd.DataFrame({r.id: on_sessions(r, sessions) for r in act})
    corr = df.corr()
    out["matrix"] = corr.where(corr.notna(), None).to_numpy().tolist()
    if len(ids) == 1:
        labels = [1]
    else:
        dist = np.array((1.0 - corr.fillna(0.0)).clip(lower=0.0), dtype=float)  # writable copy
        np.fill_diagonal(dist, 0.0)
        z = linkage(squareform(dist, checks=False), method="average")
        labels = fcluster(z, t=1.0 - config.CLUSTER_THRESHOLD, criterion="distance").tolist()
    renum: dict[int, int] = {}
    for lab in labels:  # number clusters 1, 2, ... in order of first appearance in ids
        renum.setdefault(lab, len(renum) + 1)
    cluster_of = {sid: renum[lab] for sid, lab in zip(ids, labels)}
    out["clusters"] = [{"cluster": c, "members": [s for s in ids if cluster_of[s] == c]}
                       for c in sorted(set(cluster_of.values()))]
    return out, cluster_of


# --------------------------------------------------------------------------- #
# writing everything
# --------------------------------------------------------------------------- #
def write_results(runs: list[StrategyRun], market: MarketData, out_dir: Path = config.RESULTS_DIR,
                  ledger_dir: Path = config.LEDGER_DIR, generated_at: str | None = None) -> list[dict]:
    """Write results/index.json, strategies/<id>.json, returns.json, correlation.json.

    Returns the index rows (also used for the console summary).
    """
    out_dir = Path(out_dir)
    registry = ledger.read_registry(ledger_dir)
    trials = [r for r in runs if r.status == "active" and r.ok and not r.entry.is_benchmark]
    trial_sharpes = [metrics.daily_sharpe(r.result.returns, r.result.rf, r.result.periods_per_year) for r in trials]
    sessions = market.prices.index
    corr, cluster_of = correlation_block(runs, sessions)
    first = sessions[bt.first_oos_index(sessions)]

    rows = []
    (out_dir / "strategies").mkdir(parents=True, exist_ok=True)
    for run in runs:
        meta = run.entry.meta or {"id": run.id, "name": run.id}
        is_trial = run in trials
        bench = benchmark_for(run, runs)
        bt_block, stats = (backtest_block(run, market, bench, trial_sharpes if is_trial else None)
                           if run.ok else (None, None))
        live = live_block(run.id, registry, market, ledger_dir, run.cost_bps, run.calendar)
        bench_ret = bench.result.returns if (bench is not None and bench.ok and run.id != bench.id) else None
        decay = metrics.decay_block(meta, run.result.returns if run.ok else None,
                                    run.result.rf if run.ok else None, bench_ret,
                                    run.result.periods_per_year if run.ok else config.TRADING_DAYS)
        factor_ret = None
        if run.ok:   # the factors are on NYSE sessions: put crypto days on them first
            factor_ret = (run.result.returns if run.result.calendar in (cal.NYSE, cal.FUTURES)
                          else on_sessions(run, sessions).dropna())
        stub = run.status == "not_replicable"
        detail = {
            "id": run.id,
            "meta": meta,
            "code": None if stub else run.entry.code,
            "code_hash": None if stub else run.entry.code_hash,
            "status": run.status,
            "error": run.error,
            "validation": run.validation,
            "backtest": bt_block,
            "live": None if stub else live,
            "decay": decay,
            "factors": metrics.factor_regression(factor_ret, market.factors) if run.ok else None,
            "current_weights": current_weights(run.result) if run.ok else None,
        }
        write_json(out_dir / "strategies" / f"{run.id}.json", detail)

        paper = meta.get("paper")
        rows.append({
            "id": run.id,
            "name": meta.get("name", run.id),
            "status": run.status,
            "status_reason": (run.error[:500] if run.error else meta.get("status_reason")),
            "origin": meta.get("origin"),
            "verified": bool(meta.get("verified", False)),
            "is_benchmark": bool(meta.get("is_benchmark", False)),
            "category": meta.get("category"),
            "asset_class": meta.get("asset_class", []),
            "instruments": meta.get("instruments", []),
            "rebalance": meta.get("rebalance"),
            "calendar": run.calendar,
            "summary": meta.get("summary"),
            "paper": {k: paper.get(k) for k in INDEX_PAPER_KEYS} if paper else None,
            "backtest": ({k: stats[k] for k in INDEX_BACKTEST_KEYS}
                         | {"start": bt_block["start"], "start_note": bt_block["start_note"]}) if stats else None,
            "live": ({k: live.get(k) for k in ("start", "end", "days", "total_return")}
                     | {"sharpe": (live["stats"] or {}).get("sharpe")}) if (live and not stub) else None,
            "decay": {k: decay[k] for k in ("paper_sharpe", "oos_start", "oos_sharpe", "delta")},
            "deflated_sharpe": stats["deflated_sharpe"] if stats else None,
            "turnover": stats["turnover"] if stats else None,
            "breakeven_bps": stats["breakeven_bps"] if stats else None,
            "cluster": cluster_of.get(run.id),
        })

    # remove detail files of strategies that no longer exist
    keep = {f"{r.id}.json" for r in runs}
    for p in (out_dir / "strategies").glob("*.json"):
        if p.name not in keep:
            p.unlink()

    now = generated_at or pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    index = {
        "generated_at": now,
        "oos_start": config.OOS_START,
        "data_start": f"{first:%Y-%m-%d}",
        "data_end": f"{market.end:%Y-%m-%d}",
        "n_trials": len(trials),
        "benchmark_id": config.BENCHMARK_ID,
        "backtests": dict(LAST_REUSE) or None,
        "config": {
            "oos_start": config.OOS_START, "exec_lag": config.EXEC_LAG,
            "default_cost_bps": config.DEFAULT_COST_BPS, "borrow_spread_bps": config.BORROW_SPREAD_BPS,
            "max_gross_leverage": config.MAX_GROSS_LEVERAGE, "risk_free_ticker": config.RISK_FREE_TICKER,
            "oos_min_days": config.OOS_MIN_DAYS, "min_backtest_years": config.MIN_BACKTEST_YEARS,
            "factor_model": config.FACTOR_MODEL, "factor_se": f"Newey-West HAC, {config.NEWEY_WEST_LAGS} lags",
            "cluster_threshold": config.CLUSTER_THRESHOLD,
            "crypto": {"cost_bps": config.CRYPTO_COST_BPS, "borrow_spread_bps": config.CRYPTO_BORROW_SPREAD_BPS,
                       "days_per_year": config.CRYPTO_DAYS_PER_YEAR, "benchmark_id": config.CRYPTO_BENCHMARK_ID,
                       "intraday_tickers": list(config.CRYPTO_INTRADAY_TICKERS)},
            "forex": {"cost_bps": config.FOREX_COST_BPS, "financing_spread_bps": config.FOREX_FINANCING_SPREAD_BPS,
                      "days_per_year": config.FOREX_DAYS_PER_YEAR, "benchmark_id": config.FOREX_BENCHMARK_ID,
                      "currencies": list(config.FOREX_CURRENCIES),
                      "rate_series": {c: s for c, (s, _) in config.FOREX_RATE_SERIES.items()}},
            "futures": {"cost_bps": config.FUTURES_COST_BPS, "roll_cost": "2 x cost_bps on the position",
                        "days_per_year": config.TRADING_DAYS, "benchmark_id": config.FUTURES_BENCHMARK_ID,
                        "max_rank": config.FUTURES_MAX_RANK,
                        "roll": (f"most open interest (previous session's) among the nearest "
                                 f"{config.FUTURES_ROLL_CANDIDATES} months with real open interest, never back"),
                        "markets": {f"{r}=F": name for r, (name, _) in config.FUTURES_ROOTS.items()}},
            "universes": {name: {"name": u["name"], "data_start": config.UNIVERSE_DATA_START,
                                 "members_today": (int(market.universes[name].members.iloc[-1].sum())
                                                   if name in market.universes else None),
                                 "stocks": (int(market.universes[name].members.shape[1])
                                            if name in market.universes else None)}
                          for name, u in config.UNIVERSES.items()},
        },
        "strategies": rows,
    }
    write_json(out_dir / "index.json", index, indent=1)

    act = [r for r in runs if r.status == "active" and r.ok]
    dates = sessions[sessions >= first]
    write_json(out_dir / "returns.json", {
        "dates": _dates(dates),
        "rf": market.rf.reindex(dates).tolist(),
        "series": {r.id: on_sessions(r, dates).tolist() for r in act},
    })
    write_json(out_dir / "correlation.json", corr, indent=1)
    return rows


def print_summary(runs: list[StrategyRun], rows: list[dict] | None = None) -> None:
    """Readable console table of every strategy."""
    by_id = {r["id"]: r for r in rows or []}

    def pct(x):
        return f"{x * 100:7.2f}%" if x is not None else "       -"

    def num(x, w=6):
        return f"{x:{w}.2f}" if x is not None else " " * (w - 1) + "-"

    print(f"\n{'id':38} {'status':15} {'CAGR':>8} {'vol':>8} {'Sharpe':>6} {'maxDD':>8} {'turn':>6} {'DSR':>6}")
    print("-" * 102)
    for run in runs:
        row = by_id.get(run.id) or {}
        st, turn, dsr = row.get("backtest"), row.get("turnover"), row.get("deflated_sharpe")
        if run.ok and st is None:  # --only dry run: no index rows, compute here (no DSR)
            st = metrics.compute_stats(run.result.returns, run.result.rf, trades=run.result.trades,
                                       periods=run.result.periods_per_year)
            turn = st["turnover"]
        if st:
            print(f"{run.id:38} {run.status:15} {pct(st['cagr'])} {pct(st['vol'])} {num(st['sharpe'])} "
                  f"{pct(st['max_drawdown'])} {num(turn)} {num(dsr)}")
        else:
            print(f"{run.id:38} {run.status:15}")
        if run.error:
            print(f"    ! {run.error.splitlines()[0][:300]}")
