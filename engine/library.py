"""Run the library: validate and backtest every strategy, reusing what has not changed.

    entries = loader.discover()
    market  = data.load_market(required_tickers(entries))
    runs    = run_library(entries, market, config.RUNS_CACHE_DIR)

A strategy that fails validation or raises during the backtest gets status "failed" with the
error text; the others still run.

What reruns, and what does not (:func:`run_library`):

* nothing changed: the stored run is used as it is;
* new sessions, or prices corrected in the last config.RESUME_SESSIONS sessions: the stored
  backtest goes on from its state (bt.extend_backtest);
* the strategy's code or meta.json, an older price, or the engine code a backtest runs through
  (:func:`_engine_fingerprint`) changed: a full backtest from 2018.
"""
from __future__ import annotations

import ast
import hashlib
import json
import logging
import pickle
import re
import signal
import sys
import threading
import traceback
from compression import zstd
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from engine import backtest as bt
from engine import calendar as cal
from engine import config
from engine.data import MarketData
from engine.loader import StrategyEntry, load_strategy_class
from engine.universe import split_universe
from engine.validate import validate, validate_meta_only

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
    if entry.meta is None:
        return StrategyRun(entry, "failed", entry.meta_error, None, None)
    if entry.status == "not_replicable":
        report = validate_meta_only(entry)
        if not report["passed"]:
            return StrategyRun(entry, "failed", f"meta.json invalid: {report['checks'][0]['detail']}", report, None)
        return StrategyRun(entry, "not_replicable", None, report, None)
    try:
        report, cls = validate(entry, market)
    except Exception as exc:  # a bug in validation itself should not stop the run
        return StrategyRun(entry, "failed", f"validation crashed: {type(exc).__name__}: {exc}", None, None)
    if not report["passed"]:
        bad = [f"{c['name']}: {c['detail']}" for c in report["checks"]
               if not c["passed"] and not c["detail"].startswith("skipped")]
        return StrategyRun(entry, "failed", "validation failed. " + " | ".join(bad), report, None)
    try:
        result = bt.check_traded(bt.run_backtest(cls(), market))
    except bt.StrategyError as exc:
        return StrategyRun(entry, "failed", f"backtest failed: {exc}", report, None)
    except Exception as exc:
        tb = traceback.format_exc(limit=3)
        return StrategyRun(entry, "failed", f"backtest crashed: {type(exc).__name__}: {exc}\n{tb}", report, None)
    status = entry.status if entry.status in ("retired", "failed") else "active"
    return StrategyRun(entry, status, None, report, result, cls)


BENCHMARK_IDS = (config.BENCHMARK_ID, config.CRYPTO_BENCHMARK_ID, config.FOREX_BENCHMARK_ID)


def run_library(entries: list[StrategyEntry], market: MarketData | None,
                cache_dir: Path | None = None, workers: int | None = None) -> list[StrategyRun]:
    """run_one for every entry, benchmarks first (order otherwise preserved).

    With ``cache_dir`` (config.RUNS_CACHE_DIR), each finished run is kept there and reused as
    the module docstring says. Validation checks that strategies are deterministic, so a reused
    run is exactly the run that would be computed.

    The runs still to compute are spread over ``workers`` processes (default:
    config.RUN_WORKERS for 20 strategies or more).
    """
    ordered = sorted(entries, key=lambda e: e.id not in BENCHMARK_IDS)
    if workers is None:
        workers = config.RUN_WORKERS if len(ordered) >= 20 else 1
    LAST_REUSE.clear()
    if cache_dir is None:
        return _run_many(ordered, market, workers)

    engines = {False: _engine_fingerprint(False), True: _engine_fingerprint(True)}
    hasher = MarketHasher(market)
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
        parts[e.id] = {"engine": engines[intraday], "data": hasher.strategy(e), "code": str(e.code_hash),
                       "meta": json.dumps(e.meta, sort_keys=True, default=str) + str(e.meta_error)}
        keys[e.id] = hashlib.sha256("|".join([e.id] + list(parts[e.id].values())).encode()).hexdigest()
        reason = "new"
        try:
            stored = read_run(cache_dir, e.id)
            if stored["key"] == keys[e.id]:
                run = StrategyRun(e, **stored["run"])
                if run.result is not None:
                    run.strategy_cls = load_strategy_class(e)
                out[e.id] = run
                continue
            old, res = stored["parts"], stored["run"]["result"]
            reason = next((k for k in parts[e.id] if old.get(k) != parts[e.id][k]), "other")
            if reason == "data" and res is not None and res.state and all(
                    old[k] == parts[e.id][k] for k in ("code", "meta")):
                if hasher.prefix(e, res.state["date"]) != stored["prefix"]:
                    reason = "older data"
                elif _full_rerun_due(e.id, stored["full"], market):
                    reason = "periodic full run"
                else:
                    previous[e.id], full_of[e.id] = res, stored["full"]
                    reason = "extended"
        except FileNotFoundError:
            pass
        except Exception:      # unreadable, or written by an older version: run it again
            reason = "unreadable"
        reasons[reason] = reasons.get(reason, 0) + 1
    todo = [e for e in ordered if e.id not in out]
    LAST_REUSE.update({"reused": len(out), "extended": len(previous), "rerun": len(todo) - len(previous),
                       "why": dict(sorted(reasons.items()))})

    def store(run: StrategyRun) -> None:
        """Keep a finished run at once, so a job cut short still saves its progress."""
        state = run.result.state if run.result is not None else None
        write_run(cache_dir, run, key=keys[run.id], parts=parts[run.id],
                  prefix=hasher.prefix(by_id[run.id], state["date"]) if state else None,
                  full=full_of.get(run.id) or (run.result.returns.index[-1] if state else None))

    for run in _run_many(todo, market, workers, on_done=store, previous=previous):
        out[run.id] = run
    return [out[e.id] for e in ordered]


# --------------------------------------------------------------------------- #
# stored runs: <cache_dir>/<id>.run
# --------------------------------------------------------------------------- #
def write_run(folder: Path, run: StrategyRun, **about) -> None:
    """Store a finished run (compressed pickle) with ``about`` it: key, parts, prefix, full."""
    kept = {"status": run.status, "error": run.error, "validation": run.validation, "result": run.result}
    path = Path(folder) / f"{run.id}.run"
    part = path.with_suffix(".part")
    part.write_bytes(zstd.compress(pickle.dumps(about | {"run": kept}, protocol=pickle.HIGHEST_PROTOCOL)))
    part.replace(path)


def read_run(folder: Path, sid: str) -> dict:
    """What :func:`write_run` stored. FileNotFoundError if there is none. Only our own files are read here."""
    return pickle.loads(zstd.decompress((Path(folder) / f"{sid}.run").read_bytes()))


def load_runs(entries: list[StrategyEntry], folder: Path) -> tuple[list[StrategyRun], list[str]]:
    """The stored runs of ``entries``, benchmarks first, and the ids that have none for their
    current code."""
    runs, missing = [], []
    for e in sorted(entries, key=lambda e: e.id not in BENCHMARK_IDS):
        try:
            stored = read_run(folder, e.id)
        except FileNotFoundError:
            stored = None
        if stored is None or stored["parts"]["code"] != str(e.code_hash):
            missing.append(e.id)
        else:
            runs.append(StrategyRun(e, **stored["run"]))
    return runs, missing


def shard_of(sid: str, n: int) -> int:
    """Which of ``n`` parallel jobs (0 .. n-1) runs strategy ``sid``: always the same one, so each
    job's stored runs are its own."""
    return int(hashlib.sha256(sid.encode()).hexdigest()[:8], 16) % n


def _full_rerun_due(sid: str, full: pd.Timestamp, market: MarketData | None) -> bool:
    """True when strategy ``sid``, last run in full through ``full``, is due a full rerun: every
    config.EXTEND_FULL_DAYS to twice that (spread by id, so the library's reruns do not fall on
    one day). An extension ignores that dividends rescale older adjusted prices; this keeps a
    rule on price levels in step with a full run."""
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
    if entry.meta is None or entry.status == "not_replicable" or market is None:
        return run_one(entry, market)
    try:
        report, cls = validate(entry, market)
    except Exception:
        return run_one(entry, market)
    if not report["passed"]:
        return run_one(entry, market)        # reports the failure exactly as a full run does
    try:
        result = bt.extend_backtest(cls(), market, previous)
    except bt.StrategyError as exc:
        return StrategyRun(entry, "failed", f"backtest failed: {exc}", report, None)
    except Exception:
        return run_one(entry, market)
    if result is None:
        return run_one(entry, market)
    status = entry.status if entry.status in ("retired", "failed") else "active"
    return StrategyRun(entry, status, None, report, result, cls)


@contextmanager
def _time_limit(seconds: float):
    """Raise TimeoutError in the running strategy after ``seconds`` (where the system can: Linux)."""
    if not hasattr(signal, "SIGALRM") or threading.current_thread() is not threading.main_thread():
        yield
        return

    def stop(*_):
        raise TimeoutError(f"still running after {seconds / 60:.0f} minutes (config.STRATEGY_TIMEOUT_S)")

    before = signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, seconds, 30)     # again every 30 s, should the strategy catch it
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, before)


def _run(entry: StrategyEntry, market: MarketData | None, previous: bt.BacktestResult | None) -> StrategyRun:
    try:
        with _time_limit(config.STRATEGY_TIMEOUT_S):
            return run_one(entry, market) if previous is None else extend_one(entry, market, previous)
    except TimeoutError as exc:
        return StrategyRun(entry, "failed", str(exc), None, None)


def _worker_init(market: MarketData | None, entries: list[StrategyEntry], previous: dict | None = None) -> None:
    _WORKER["market"], _WORKER["entries"], _WORKER["previous"] = market, entries, previous or {}


def _worker_run(i: int) -> tuple:
    e = _WORKER["entries"][i]
    run = _run(e, _WORKER["market"], _WORKER["previous"].get(e.id))
    return run.status, run.error, run.validation, run.result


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


# The engine code a backtest runs through. Everything else reaches a backtest only as market data,
# which each strategy's own fingerprint covers (MarketHasher), or comes after it (ledger, metrics,
# report): a change there reruns nothing. The intraday modules count for intraday strategies only.
_ENGINE = ("backtest.py", "bars.py", "calendar.py", "costs.py", "interface.py", "library.py", "loader.py", "validate.py")
_ENGINE_INTRADAY = ("intraday.py", "alpaca.py", "coinbase.py", "dukascopy.py")
# Settings that cannot change a backtest: folders, addresses, and how the work is spread.
_NOT_BACKTEST = ("ROOT", "RUN_WORKERS", "EXTEND_FULL_DAYS", "RESUME_SESSIONS", "STRATEGY_TIMEOUT_S", "FF_FILES",
                 "FF_REFRESH_DAYS", "NEWEY_WEST_LAGS", "FACTOR_MODEL", "FACTOR_NAMES", "FACTOR_MIN_OBS",
                 "CLUSTER_THRESHOLD", "LIVE_MIN_DAYS_FOR_STATS", "OOS_MIN_DAYS", "UNIVERSES", "FOREX_RATE_SERIES")


def _code(path: Path) -> str:
    """The code of a module without comments, docstrings and layout, so only real changes count."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list):
            node.body = [x for x in body if not (isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant)
                                                 and isinstance(x.value.value, str))]
    return ast.dump(tree)


def _engine_fingerprint(intraday: bool = False) -> str:
    """Hash of everything but data and strategy that a backtest depends on: the engine's code
    (_ENGINE), its settings, the meta.json schema, and the versions of Python and the numeric
    packages. Python counts by major.minor: GitHub's machines carry different patch releases."""
    h = hashlib.sha256(f"{sys.version_info[:2]}|{pd.__version__}|{np.__version__}".encode())
    here = Path(__file__).resolve().parent
    for name in _ENGINE + (_ENGINE_INTRADAY if intraday else ()):
        h.update(f"{name}|{_code(here / name)}".encode())
    for name, value in sorted(vars(config).items()):
        if name.isupper() and name not in _NOT_BACKTEST and not name.endswith(("_DIR", "_URL")):
            if isinstance(value, (set, frozenset)):     # a set is printed in another order by every process
                value = sorted(value)
            h.update(f"{name}={value!r}".encode())
    h.update("|".join(sorted(config.UNIVERSES)).encode())
    for p in sorted(Path(config.SCHEMA_DIR).glob("*.json")):
        h.update(json.dumps(json.loads(p.read_text(encoding="utf-8")), sort_keys=True).encode())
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

    A strategy's validation and backtest read one market (``market.for_universe``), and from it
    only the calendar, sessions, cash rate and data errors; its instruments' prices, bid-ask
    spread, carry and rolls (an index universe: the whole price and membership tables); and, for an intraday
    strategy, its instruments' minute bars. So a new ticker, a new crypto day or a forex update
    leaves every other strategy's key as it was. Hashes are computed once per run.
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
        """What every strategy on market ``m`` reads (in prefix(): without the data's end). Never what
        else happens to be loaded with it: which indexes are depends on the other strategies of the run."""
        def make() -> str:
            h = hashlib.sha256()
            for x in (m.calendar, m.prices.index, m.cal, m.rf, m.carry_error, m.data_error):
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

    def _prices(self, m: MarketData, cols: list[str]) -> tuple:
        """The prices of ``cols`` as hashed. In prefix(): the stored index (MarketData.base), whose
        old rows stay the same to the last bit while dividends and splits rescale the prices.
        For a market without one: which prices are missing, and the daily returns to 10 decimals.
        """
        if self.upto is None:
            return (m.prices[cols],)
        if m.base is not None:
            return (self._cut(m.base[cols]),)
        now = self._cut(m.prices[cols])
        return (now.notna(), now.pct_change(fill_method=None).round(10))

    def _ticker(self, m: MarketData, t: str, minutes: bool) -> str:
        def make() -> str:
            h = hashlib.sha256(t.encode())
            if m.prices is not None and t in m.prices.columns:
                for x in self._prices(m, [t]):
                    _add(h, x)
            else:
                _add(h, None)
            for frame in (m.carry, m.rolls):
                _add(h, self._cut(frame[t]) if frame is not None and t in frame.columns else None)
            _add(h, m.spreads.get(t))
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
                cols, members = list(m.prices.columns), m.members
            else:
                # up to ``upto`` a strategy reads only stocks that were members by then (plus its
                # plain tickers): a stock joining later must not count through its earlier prices
                members = self._cut(m.members)
                members = members.loc[:, members.any(axis=0).to_numpy()]
                cols = [c for c in m.prices.columns if c in members.columns or c not in m.members.columns]
            for x in (*self._prices(m, cols), members, m.universe_key, m.carry, m.rolls):
                _add(h, self._cut(x))
            _add(h, [(t, m.spreads.get(t)) for t in sorted(cols)])
            u = m.universes.get(m.universe_key[0]) if m.universe_key else None
            _add(h, self._cut(u.counts) if u is not None else None)
            if m.accounts is not None:
                h.update(m.accounts.fingerprint(self.upto).encode())
            if self.upto is None and u is not None:       # shown in the validation report
                _add(h, (u.missing, u.notes))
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
        elif m.bars is not None and re.search(r"^\s+fields\b", entry.code, re.M):      # reads daily bars too
            _, plain = split_universe(tickers)
            members = self._cut(m.members) if m.members is not None else None
            stocks = [] if members is None else list(members.columns[members.any(axis=0).to_numpy()])
            own += "|" + self._once("bars", m, tuple(plain), lambda: m.bars.fingerprint(plain + stocks, self.upto))
        return hashlib.sha256(f"{self._base(m)}|{m.calendar}|{own}".encode()).hexdigest()

    def prefix(self, entry: StrategyEntry, upto) -> str:
        """The fingerprint of the data ``entry`` can read up to and including session ``upto``: the
        same as long as no price, rate, roll, membership or calendar row up to it changes. Then a
        backtest can go on from there (bt.extend_backtest)."""
        self.upto = pd.Timestamp(upto)
        try:
            return "prefix|" + self.strategy(entry)
        finally:
            self.upto = None
