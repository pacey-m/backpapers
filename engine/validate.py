"""Validation gate for strategy code (hand-written or AI-generated).

``validate(entry, market)`` returns ``(report, strategy_class_or_None)`` where
report is ``{"passed": bool, "checks": [{"name", "passed", "detail"}]}`` (the
``validation`` block of docs/RESULTS_FORMAT.md). A strategy is backtested only
if every check passes.

Checks, in order (a check that cannot run because an earlier one failed is
reported as failed with a "skipped: ..." detail):

1. meta_schema       meta.json matches schemas/meta.schema.json and meta.id == folder name
2. imports           static (AST): only math, numpy, pandas, engine.interface,
                     __future__, typing, dataclasses
3. forbidden_calls   static (AST): no open/eval/exec/compile/__import__/input/globals/
                     getattr/setattr/..., no os/sys/subprocess/requests/socket/inspect/gc/...,
                     no np.random, no pandas/numpy file I/O, no now()/today() and no
                     'now'/'today' strings, no frame/generator/traceback attributes
                     (f_back, gi_frame, tb_frame, ...), no pd.eval/.query/str.format,
                     no dunder attribute tricks, no ``global`` statements. The same
                     rules apply to names brought in by ``from numpy/pandas import ...``.
4. interface        module defines ``class Strategy(BaseStrategy)``; universe is a
                     non-empty list of unique strings on one calendar (all crypto pairs,
                     all currency pairs from config.FOREX_PAIRS, all futures from
                     config.FUTURES_ROOTS such as "ES=F" (daily only), or exchange-listed
                     tickers with at most one index name such as "SP500", daily only);
                     rebalance in D/W/M/I and equal to meta.rebalance;
                     lookback a positive int; intraday ("I"): bar, fields and
                     decision_times valid (stocks: 09:31-16:00 US Eastern; crypto: any
                     UTC minute, pairs in config.CRYPTO_INTRADAY_TICKERS; forex: any
                     New York minute but 17:00; or "close", "close-N")
5. universe_matches_instruments   Strategy.universe == meta.instruments (as sets)
6. data_coverage     every universe ticker has prices from the first warm-up row the
                     first decision needs, with no gaps after that (intraday: minute
                     data, no session without trades). A daily strategy with a ticker
                     that started trading too late for OOS_START starts late instead
                     (backtest.report_start; at least config.MIN_BACKTEST_YEARS left).
                     Forex: the rollover rates loaded. Futures: the private data vault
                     found (config.FUTURES_DATA_DIR). An index universe: loaded, and
                     at least config.UNIVERSE_MIN_COVERAGE of its members priced on
                     every session
7. weights_sane      on ~24 real decision dates (incl. first and last): returns a dict
                     of finite floats, keys in universe, gross <= MAX_GROSS_LEVERAGE
8. deterministic     same inputs -> same output (same instance twice, and a new instance)
9. no_input_mutation the prices DataFrame is unchanged after the call

Static checks run BEFORE the module is imported, so code that fails them is
never executed. They block honest mistakes and the known tricks for reaching
the engine's full price history (frame walking) or the data cache. They are not
a sandbox: Python cannot be made safe by inspecting source alone.

Every report lists all nine checks (in the order above), except for a
``not_replicable`` strategy, whose report is only ``meta_schema``
(:func:`validate_meta_only`).

Entry points
------------
* ``validate(entry, market)``: used by run.py / track.py (engine/report.py).
* ``validate_folder(path, market=None)``: for one candidate folder (the AI
  pipeline, pipeline/README.md). Returns the report dict and never raises:
  an unreadable meta.json or strategy.py, or a market-data download error,
  becomes a failed check. Market data is only loaded (engine.data) when the
  static and interface checks pass and no ``market`` is given.
* CLI, from the repo root (exit code 0 if every check passed, else 1)::

      .\\.venv\\Scripts\\python -m engine.validate strategies/<id>          # PASS/FAIL list
      .\\.venv\\Scripts\\python -m engine.validate strategies/<id> --json   # the report as JSON
"""
from __future__ import annotations

import argparse
import ast
import json
import logging
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from engine import backtest as bt
from engine import calendar as cal
from engine import config
from engine.data import MarketData, MarketError, load_market
from engine.interface import BaseStrategy
from engine.loader import StrategyEntry, load_entry, load_strategy_class

ALLOWED_IMPORTS = {"math", "numpy", "pandas", "engine.interface", "__future__", "typing", "dataclasses"}
FORBIDDEN_NAMES = {
    "open", "eval", "exec", "compile", "__import__", "input", "globals", "locals", "vars",
    "breakpoint", "getattr", "setattr", "delattr", "__builtins__", "exit", "quit", "help",
    "memoryview", "print",
}
FORBIDDEN_MODULES = {
    "os", "sys", "subprocess", "requests", "socket", "shutil", "pathlib", "importlib", "builtins",
    "pickle", "urllib", "http", "ctypes", "threading", "multiprocessing", "yfinance",
    # introspection: reaching the engine's frames (and its full price history) or other objects
    "inspect", "gc", "types", "traceback", "weakref", "operator",
}
FORBIDDEN_ATTRS = {
    # randomness and pandas' I/O namespace
    "random", "io",
    # pandas / numpy file and network I/O
    "to_csv", "to_excel", "to_json", "to_pickle", "to_parquet", "to_sql", "to_hdf", "to_feather",
    "to_html", "to_clipboard", "to_markdown", "to_latex", "to_stata", "to_xml", "to_orc",
    "to_string", "dump", "dumps", "load", "save", "savez", "savez_compressed", "loadtxt", "savetxt",
    "genfromtxt", "fromfile", "fromregex", "tofile", "memmap", "open_memmap", "DataSource",
    "HDFStore", "ExcelFile", "ExcelWriter",
    # wall-clock time (non-deterministic / look-ahead)
    "now", "today", "utcnow",
    # string-driven evaluation: pd.eval / DataFrame.eval / .query resolve names in the
    # caller's frames (level=, @name); "{0.attr}".format(x) does attribute access in a string
    "eval", "query", "format", "format_map",
    # numpy back doors to raw memory, compilers and test helpers that import os/sys
    "ctypeslib", "f2py", "distutils", "testing",
}
# Frame, traceback, generator, coroutine and code-object attributes (f_back, f_locals,
# tb_frame, gi_frame, cr_frame, ag_frame, co_code, ...). With them a strategy can walk up
# the call stack to the engine's full price history, i.e. see the future.
FORBIDDEN_ATTR_PREFIXES = ("f_", "tb_", "gi_", "cr_", "ag_", "co_")
# String arguments that make pd.Timestamp / pd.to_datetime / np.datetime64 read the clock.
CLOCK_STRINGS = {"now", "today", "utcnow"}
ALLOWED_DUNDERS = {"__init__"}

_SCHEMA_CACHE: dict | None = None


def _check(name: str, passed: bool, detail: str) -> dict:
    return {"name": name, "passed": bool(passed), "detail": detail}


def _skip(name: str, why: str) -> dict:
    return _check(name, False, f"skipped: {why}")


# --------------------------------------------------------------------------- #
# 1. meta.json schema
# --------------------------------------------------------------------------- #
def check_meta_schema(entry: StrategyEntry) -> dict:
    """meta.json against schemas/meta.schema.json (+ id == folder name)."""
    global _SCHEMA_CACHE
    import jsonschema

    if entry.meta is None:
        return _check("meta_schema", False, entry.meta_error or "meta.json missing")
    if _SCHEMA_CACHE is None:
        _SCHEMA_CACHE = json.loads((config.SCHEMA_DIR / "meta.schema.json").read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(_SCHEMA_CACHE)
    errors = sorted(validator.iter_errors(entry.meta), key=lambda e: list(e.path))
    msgs = [f"{'/'.join(map(str, e.path)) or '(root)'}: {e.message}" for e in errors[:8]]
    if entry.meta.get("id") != entry.id:
        msgs.append(f"id: meta.id {entry.meta.get('id')!r} must equal the folder name {entry.id!r}")
    if msgs:
        return _check("meta_schema", False, "; ".join(msgs))
    return _check("meta_schema", True, "meta.json matches schemas/meta.schema.json")


# --------------------------------------------------------------------------- #
# 2-3. static AST checks
# --------------------------------------------------------------------------- #
def check_imports(tree: ast.AST) -> dict:
    """Only ALLOWED_IMPORTS may be imported (exact module names, no relative or ``*`` imports).

    The names pulled in by ``from X import a, b`` are checked by check_forbidden.
    """
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            bad += [f"line {node.lineno}: import {a.name}" for a in node.names if a.name not in ALLOWED_IMPORTS]
        elif isinstance(node, ast.ImportFrom):
            if node.level or node.module not in ALLOWED_IMPORTS:
                bad.append(f"line {node.lineno}: from {'.' * node.level}{node.module or ''} import ...")
            elif any(a.name == "*" for a in node.names):
                bad.append(f"line {node.lineno}: from {node.module} import * (import names explicitly)")
    allowed = ", ".join(sorted(ALLOWED_IMPORTS))
    if bad:
        return _check("imports", False, "; ".join(bad[:10]) + f". Only these modules may be imported: {allowed}")
    return _check("imports", True, f"only allowed modules ({allowed})")


def _forbidden_member(name: str) -> str | None:
    """Why an attribute or imported name is not allowed, or None if it is fine."""
    if name in FORBIDDEN_MODULES:
        return "no system, network, clock or introspection access"
    if name == "random":
        return "strategies must be deterministic"
    if name in FORBIDDEN_ATTRS or name.startswith("read_"):
        return "no file I/O or wall-clock time; use only the prices passed in"
    if name.startswith(FORBIDDEN_ATTR_PREFIXES):
        return "no frame or code introspection; a strategy may only see the prices passed in"
    if name.startswith("__") and name.endswith("__") and name not in ALLOWED_DUNDERS:
        return "no dunder attributes"
    return None


def check_forbidden(tree: ast.AST) -> dict:
    """No I/O, dynamic code, wall-clock time, randomness, introspection or global state.

    The same rules apply to ``obj.attr`` and to names imported with ``from X import name``.
    This is a static gate against honest mistakes and casual tricks, not a sandbox.
    """
    bad = []
    for node in ast.walk(tree):
        ln = getattr(node, "lineno", "?")
        if isinstance(node, ast.Name):
            if node.id in FORBIDDEN_NAMES:
                bad.append(f"line {ln}: '{node.id}' is not allowed (no I/O or dynamic code in strategies)")
            elif node.id in FORBIDDEN_MODULES:
                bad.append(f"line {ln}: use of '{node.id}' is not allowed (no system, network or clock access)")
            elif node.id.startswith("read_"):
                bad.append(f"line {ln}: '{node.id}' is not allowed (no file I/O; use only the prices passed in)")
        elif isinstance(node, ast.Attribute):
            why = _forbidden_member(node.attr)
            if why:
                bad.append(f"line {ln}: attribute '.{node.attr}' is not allowed ({why})")
        elif isinstance(node, ast.ImportFrom):
            for a in node.names:
                why = _forbidden_member(a.name)
                if why:
                    bad.append(f"line {ln}: 'from {node.module} import {a.name}' is not allowed ({why})")
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if node.value.strip().lower() in CLOCK_STRINGS:
                bad.append(f"line {ln}: the string {node.value!r} is not allowed (it reads the wall clock)")
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            bad.append(f"line {ln}: 'global'/'nonlocal' is not allowed (no global state)")
    if bad:
        return _check("forbidden_calls", False, "; ".join(bad[:10]))
    return _check("forbidden_calls", True, "no I/O, dynamic code, clock, randomness, introspection or global state")


# --------------------------------------------------------------------------- #
# 4-5. interface
# --------------------------------------------------------------------------- #
def check_interface(cls, meta: dict) -> dict:
    """Strategy subclasses BaseStrategy with valid universe / rebalance / lookback."""
    problems = []
    if not (isinstance(cls, type) and issubclass(cls, BaseStrategy)):
        return _check("interface", False, "strategy.py must define 'class Strategy(BaseStrategy)'")
    uni = cls.universe
    if not isinstance(uni, list) or not uni or not all(isinstance(t, str) for t in uni):
        problems.append("universe must be a non-empty list of ticker strings")
    elif len(set(uni)) != len(uni):
        problems.append("universe has duplicate tickers")
    else:
        try:
            name = cal.calendar_of(uni)
        except ValueError as exc:
            problems.append(str(exc))
            name = None
        indexes = [t for t in uni if t in config.UNIVERSES]
        if len(indexes) > 1:
            problems.append(f"a universe may contain one index, not {indexes}")
        if indexes and cls.rebalance == "I":
            problems.append(f"index universe {indexes[0]} is for daily strategies (rebalance D, W or M), not intraday")
        if name == cal.FOREX:
            bad = [t for t in uni if t not in config.FOREX_PAIRS]
            if bad:
                problems.append(f"unsupported currency pairs {bad}: use two of {', '.join(config.FOREX_CURRENCIES)} "
                                "in market order, base first (e.g. EUR_USD, USD_JPY, EUR_GBP; config.FOREX_PAIRS)")
        if name == cal.FUTURES:
            from engine import futures
            for t in uni:
                try:
                    futures.parse_ticker(t)
                except futures.FuturesError as exc:
                    problems.append(str(exc))
                    break
            if cls.rebalance == "I":
                problems.append("futures are daily only (rebalance D, W or M): the data is daily settlement prices")
    if cls.rebalance not in ("D", "W", "M", "I"):
        problems.append(f"rebalance must be 'D', 'W', 'M' or 'I', got {cls.rebalance!r}")
    elif meta and cls.rebalance != meta.get("rebalance"):
        problems.append(f"rebalance {cls.rebalance!r} differs from meta.json rebalance {meta.get('rebalance')!r}")
    lb = cls.lookback
    if isinstance(lb, bool) or not isinstance(lb, int) or lb < 1:
        problems.append(f"lookback must be a positive int, got {lb!r}")
    if not isinstance(cls.expanding, bool):
        problems.append(f"expanding must be True or False, got {cls.expanding!r}")
    elif cls.expanding and cls.rebalance == "I":
        problems.append("expanding is for daily strategies; an intraday one sets lookback")
    if cls.rebalance != "I":
        fields = cls.fields
        if (not isinstance(fields, list) or len(set(map(str, fields))) != len(fields)
                or any(f not in config.INTRADAY_FIELDS for f in fields)):
            problems.append(f"fields must be a list of distinct {list(config.INTRADAY_FIELDS)}, got {fields!r}")
        elif set(fields) - {"close"} and uni and isinstance(uni, list) and uni[0] in config.FOREX_PAIRS:
            problems.append("currency pairs have daily closes only: no open, high, low or volume")
    if cls.weights is BaseStrategy.weights:
        problems.append("weights(prices, ctx) is not implemented")
    if cls.rebalance == "I" and not any(p.startswith("futures are daily only") for p in problems):
        problems += intraday_interface_problems(cls)
    if problems:
        return _check("interface", False, "; ".join(problems))
    extra = (f", bar {cls.bar}, decisions {', '.join(cls.decision_times)}, fields {', '.join(cls.fields)}"
             if cls.rebalance == "I" else "")
    return _check("interface", True, f"Strategy(BaseStrategy): {len(uni)} tickers, rebalance {cls.rebalance}, "
                                     f"lookback {lb}{extra}")


def intraday_interface_problems(cls) -> list[str]:
    """Problems with an intraday strategy's ``bar``, ``fields`` and ``decision_times``.

    Stocks and ETFs decide in regular hours (US Eastern); crypto pairs at any minute
    of the UTC day, and only pairs with Coinbase minute history from before 2018.
    """
    from engine.intraday import close_minus, parse_time

    try:
        name = cal.calendar_of(cls.universe) if all(isinstance(t, str) for t in cls.universe) else cal.NYSE
    except (TypeError, ValueError):
        name = cal.NYSE
    if name == cal.CRYPTO:
        return _crypto_intraday_problems(cls, close_minus, parse_time)
    if name == cal.FOREX:
        return _forex_intraday_problems(cls, close_minus, parse_time)
    problems = []
    if cls.bar not in config.INTRADAY_BARS:
        problems.append(f"bar must be one of {list(config.INTRADAY_BARS)}, got {cls.bar!r}")
    fields = cls.fields
    if (not isinstance(fields, list) or not fields or len(set(fields)) != len(fields)
            or any(f not in config.INTRADAY_FIELDS for f in fields)):
        problems.append(f"fields must be a non-empty list of distinct {list(config.INTRADAY_FIELDS)}, got {fields!r}")
    times = cls.decision_times
    if not isinstance(times, list) or not times:
        return problems + ['decision_times must be a non-empty list of "HH:MM" (US Eastern), "close" or "close-N"']
    for t in times:
        if t == "close":
            continue
        before = close_minus(t)
        if before is not None:
            if not 1 <= before <= 389:
                problems.append(f"decision time {t}: N must be 1..389 minutes before the close")
            continue
        mins = parse_time(t) if isinstance(t, str) else None
        if mins is None:
            problems.append(f'decision time {t!r} is not "HH:MM", "close" or "close-N"')
        elif not 9 * 60 + 30 < mins <= 16 * 60:
            problems.append(f"decision time {t} is outside 09:31-16:00 (regular trading hours, US Eastern)")
    return problems


def _crypto_intraday_problems(cls, close_minus, parse_time) -> list[str]:
    """intraday_interface_problems for a crypto universe (24/7, UTC times)."""
    problems = []
    if cls.bar not in config.INTRADAY_BARS:
        problems.append(f"bar must be one of {list(config.INTRADAY_BARS)}, got {cls.bar!r}")
    fields = cls.fields
    if (not isinstance(fields, list) or not fields or len(set(fields)) != len(fields)
            or any(f not in config.INTRADAY_FIELDS for f in fields)):
        problems.append(f"fields must be a non-empty list of distinct {list(config.INTRADAY_FIELDS)}, got {fields!r}")
    other = [t for t in cls.universe if t not in config.CRYPTO_INTRADAY_TICKERS]
    if other:
        problems.append(f"intraday crypto can only use {', '.join(config.CRYPTO_INTRADAY_TICKERS)} (Coinbase "
                        f"1-minute history from {config.CRYPTO_INTRADAY_DATA_START}); not {other}")
    times = cls.decision_times
    if not isinstance(times, list) or not times:
        return problems + ['decision_times must be a non-empty list of "HH:MM" (UTC), "close" or "close-N"']
    for t in times:
        if t == "close":
            continue
        before = close_minus(t)
        if before is not None:
            if not 1 <= before <= 1439:
                problems.append(f"decision time {t}: N must be 1..1439 minutes before the close (24:00 UTC)")
            continue
        mins = parse_time(t) if isinstance(t, str) else None
        if mins is None:
            problems.append(f'decision time {t!r} is not "HH:MM" (UTC), "close" or "close-N"')
        elif mins == 0:
            problems.append('decision time 00:00 is the previous day\'s close: use "close"')
    return problems


def _forex_intraday_problems(cls, close_minus, parse_time) -> list[str]:
    """intraday_interface_problems for a forex universe (17:00-17:00 New York sessions)."""
    problems = []
    if cls.bar not in config.INTRADAY_BARS:
        problems.append(f"bar must be one of {list(config.INTRADAY_BARS)}, got {cls.bar!r}")
    fields = cls.fields
    if (not isinstance(fields, list) or not fields or len(set(fields)) != len(fields)
            or any(f not in config.INTRADAY_FIELDS for f in fields)):
        problems.append(f"fields must be a non-empty list of distinct {list(config.INTRADAY_FIELDS)}, got {fields!r}")
    times = cls.decision_times
    if not isinstance(times, list) or not times:
        return problems + ['decision_times must be a non-empty list of "HH:MM" (New York), "close" or "close-N"']
    for t in times:
        if t == "close":
            continue
        before = close_minus(t)
        if before is not None:
            if not 1 <= before <= 1439:
                problems.append(f"decision time {t}: N must be 1..1439 minutes before the close (17:00 New York)")
            continue
        mins = parse_time(t) if isinstance(t, str) else None
        if mins is None:
            problems.append(f'decision time {t!r} is not "HH:MM" (New York), "close" or "close-N"')
        elif mins == 17 * 60:
            problems.append('decision time 17:00 is the session\'s close: use "close"')
    return problems


def check_universe(cls, meta: dict) -> dict:
    """Strategy.universe must equal meta.instruments."""
    uni, ins = set(cls.universe), set(meta.get("instruments") or [])
    if uni == ins:
        return _check("universe_matches_instruments", True, f"universe == instruments ({len(uni)} tickers)")
    return _check("universe_matches_instruments", False,
                  f"Strategy.universe and meta.instruments differ: only in code {sorted(uni - ins)}, "
                  f"only in meta.json {sorted(ins - uni)}")


# --------------------------------------------------------------------------- #
# 6-9. runtime checks on real data
# --------------------------------------------------------------------------- #
def check_data_coverage(cls, market: MarketData) -> dict:
    """Every ticker must have prices from the first warm-up row onward, without gaps.

    The warm-up ends at the initial decision before the first reported session:
    OOS_START, or later for an instrument that started trading too late for it
    (backtest.report_start, which also enforces config.MIN_BACKTEST_YEARS).
    """
    if cls.rebalance == "I":
        from engine import intraday
        return _check("data_coverage", *intraday.coverage(cls, market))
    if market.calendar == cal.FOREX and market.carry_error:
        return _check("data_coverage", False, market.carry_error)
    if market.data_error:
        return _check("data_coverage", False, market.data_error)
    idx = market.prices.index
    names = [t for t in cls.universe if t in config.UNIVERSES]
    plain = [t for t in cls.universe if t not in config.UNIVERSES]
    where = {cal.FOREX: "the ECB reference rates", cal.FUTURES: "config.FUTURES_ROOTS (the data vault's markets)"
             }.get(market.calendar, "Yahoo Finance")
    problems = []
    for t in plain:
        if t not in market.prices.columns:
            problems.append(f"{t}: no price data was downloaded (check the ticker on {where})")
        elif market.prices[t].isna().all():
            problems.append(f"{t}: no prices at all")
    if problems:
        return _check("data_coverage", False, "; ".join(problems))
    try:
        start, note = bt.report_start(market, list(cls.universe), int(cls.lookback))
        bt.check_bars(cls, market)
    except bt.StrategyError as exc:
        return _check("data_coverage", False, str(exc))
    first = bt.initial_decision_index(idx, start)
    warm = first - bt.window_length(market, cls)(first) + 1
    need = idx[warm]
    for t in plain:
        s = market.prices[t].iloc[warm:]
        if s.isna().any():
            problems.append(f"{t}: missing prices on {int(s.isna().sum())} sessions, first {s[s.isna()].index[0]:%Y-%m-%d}")
    extra = ""
    if names:
        data = market.universes.get(names[0])
        cover = data.coverage().reindex(idx).iloc[warm:]
        worst = float(cover.min())
        if worst < config.UNIVERSE_MIN_COVERAGE:
            problems.append(f"{names[0]}: only {worst:.1%} of the index members have a price on "
                            f"{cover.idxmin():%Y-%m-%d} (at least {config.UNIVERSE_MIN_COVERAGE:.0%} needed)")
        gone = f"; no prices for {len(data.missing)} former member(s): {', '.join(data.missing[:10])}" if data.missing else ""
        extra = (f"; {names[0]}: {data.members.shape[1]} stocks were members since {idx[0]:%Y}, "
                 f"at least {worst:.1%} of members priced on every session{gone}; " + "; ".join(data.notes))
    if problems:
        return _check("data_coverage", False, "; ".join(problems))
    return _check("data_coverage", True, f"all tickers priced from {need:%Y-%m-%d} (warm-up start) to {idx[-1]:%Y-%m-%d}"
                  + (f"; late start {start:%Y-%m-%d}: {note}" if note else "") + extra)


def _samples(cls, market: MarketData) -> list[tuple[pd.Timestamp, object, object]]:
    """About VALIDATION_SAMPLES real decision points: [(date, window factory, ctx)], first and last included.

    The factory returns a fresh copy of the prices the strategy would see there.
    """
    if cls.rebalance == "I":
        from engine import intraday
        return intraday.sample_calls(cls, market, config.VALIDATION_SAMPLES)
    start, _ = bt.report_start(market, list(cls.universe), int(cls.lookback))   # data_coverage passed
    dec = bt.decision_indices(market, cls.rebalance, start)
    k = min(config.VALIDATION_SAMPLES, len(dec))
    picks = sorted(set(np.linspace(0, len(dec) - 1, k).round().astype(int).tolist()))
    idx = market.prices.index
    rows_at = bt.universe_rows(market, list(cls.universe), list(market.prices.columns))
    return [(idx[dec[p]], (lambda i=dec[p]: bt.price_window(market, cls, i)),
             bt.context_for(market, idx[dec[p]], rows_at(dec[p])[0], cls)) for p in picks]


def _same(a: dict | None, b: dict | None) -> bool:
    """Equal weights (NaN equals NaN here: a NaN is weights_sane's problem, not non-determinism).

    ``None`` ("keep as held"), as the whole result or one ticker's value, only equals ``None``.
    """
    if a is None or b is None:
        return a is None and b is None

    def eq(x, y) -> bool:
        if x is None or y is None:
            return x is None and y is None
        x, y = float(x), float(y)
        return (math.isnan(x) and math.isnan(y)) or math.isclose(x, y, rel_tol=1e-12, abs_tol=1e-12)

    keys = set(a) | set(b)
    return all(eq(a.get(k, 0.0), b.get(k, 0.0)) for k in keys)


def check_weights_sane(cls, market: MarketData) -> dict:
    """Call weights() on sample decision dates and validate each result."""
    samples = _samples(cls, market)
    if not samples:
        return _check("weights_sane", False, "no decision dates in the data")
    inst = cls()
    max_gross = 0.0
    for date, window, ctx in samples:
        try:
            win = window()
            cols = win.columns   # an index universe trades that day's members
            # intraday with several fields: (field, ticker) columns; the weights are keyed by ticker
            tickers = list(dict.fromkeys(cols.get_level_values(-1))) if isinstance(cols, pd.MultiIndex) else list(cols)
            w = inst.weights(win, ctx)
            vec = bt.check_weights(w, tickers, date)
        except bt.StrategyError as exc:
            return _check("weights_sane", False, str(exc))
        except Exception as exc:
            return _check("weights_sane", False, f"{date:%Y-%m-%d}: weights() raised {type(exc).__name__}: {exc}")
        max_gross = max(max_gross, float(np.nansum(np.abs(vec))))   # NaN = keep as held (holds nothing here)
    d0, d1 = samples[0][0], samples[-1][0]
    return _check("weights_sane", True, f"{len(samples)} decision dates {d0:%Y-%m-%d}..{d1:%Y-%m-%d}: "
                                        f"finite weights, keys in universe, max gross {max_gross:.2f}")


def check_deterministic(cls, market: MarketData) -> dict:
    """Same instance twice and a fresh instance must give identical weights."""
    samples = _samples(cls, market)
    picks = [samples[0], samples[len(samples) // 2], samples[-1]]
    a = cls()
    for date, window, ctx in picks:
        try:
            w1 = a.weights(window(), ctx)
            w2 = a.weights(window(), ctx)
            w3 = cls().weights(window(), ctx)
        except Exception as exc:
            return _check("deterministic", False, f"{date:%Y-%m-%d}: weights() raised {type(exc).__name__}: {exc}")
        if not (_same(w1, w2) and _same(w1, w3)):
            return _check("deterministic", False, f"{date:%Y-%m-%d}: repeated calls with the same prices gave "
                                                  f"different weights ({w1} vs {w2} vs {w3}); remove any state or randomness")
    return _check("deterministic", True, f"identical weights on repeated calls ({len(picks)} dates)")


def check_no_mutation(cls, market: MarketData) -> dict:
    """weights() must not modify the prices DataFrame it receives."""
    for date, window, ctx in _samples(cls, market)[:3]:
        win = window()
        snapshot = win.copy(deep=True)
        try:
            cls().weights(win, ctx)
        except Exception as exc:
            return _check("no_input_mutation", False, f"weights() raised {type(exc).__name__}: {exc}")
        if not (win.shape == snapshot.shape and win.equals(snapshot)):
            return _check("no_input_mutation", False, f"{date:%Y-%m-%d}: weights() modified the "
                                                      "prices DataFrame; work on a copy (prices.copy())")
    return _check("no_input_mutation", True, "prices unchanged after weights()")


# --------------------------------------------------------------------------- #
# entry point
# --------------------------------------------------------------------------- #
RUNTIME_CHECKS = ["interface", "universe_matches_instruments", "data_coverage", "weights_sane",
                  "deterministic", "no_input_mutation"]
NO_MARKET = "no market data"


def _unparsable(checks: list[dict], detail: str) -> tuple[dict, None]:
    """Report for code that cannot be parsed: ``imports`` fails with ``detail``, the rest are skipped."""
    checks.append(_check("imports", False, detail))
    checks += [_skip(n, "strategy.py is missing or could not be parsed") for n in ["forbidden_calls"] + RUNTIME_CHECKS]
    return {"passed": False, "checks": checks}, None


def validate(entry: StrategyEntry, market: MarketData | None) -> tuple[dict, type | None]:
    """Run all checks on one strategy. Returns (report, Strategy class if every check passed)."""
    checks = [check_meta_schema(entry)]
    if entry.code is None:
        return _unparsable(checks, "strategy.py is missing")
    try:
        tree = ast.parse(entry.code, filename=str(entry.code_path))
    except (SyntaxError, ValueError) as exc:  # ValueError: e.g. null bytes in the source
        return _unparsable(checks, f"syntax error line {getattr(exc, 'lineno', '?')}: {getattr(exc, 'msg', exc)}")
    checks += [check_imports(tree), check_forbidden(tree)]
    static_ok = all(c["passed"] for c in checks[1:])
    cls = None
    if static_ok:
        try:
            cls = load_strategy_class(entry)
        except Exception as exc:
            checks.append(_check("interface", False, f"importing strategy.py failed: {type(exc).__name__}: {exc}"))
    if cls is None:
        why = "fix the import/forbidden_calls problems first" if not static_ok else "strategy.py could not be imported"
        done = {c["name"] for c in checks}
        checks += [_skip(n, why) for n in RUNTIME_CHECKS if n not in done]
        return {"passed": False, "checks": checks}, None

    checks.append(check_interface(cls, entry.meta or {}))
    checks.append(check_universe(cls, entry.meta or {}) if checks[-1]["passed"]
                  else _skip("universe_matches_instruments", "interface check failed"))
    if not checks[-2]["passed"]:
        checks += [_skip(n, "interface check failed") for n in RUNTIME_CHECKS[2:]]
        return {"passed": False, "checks": checks}, None
    if market is None:
        checks += [_skip(n, NO_MARKET) for n in RUNTIME_CHECKS[2:]]
        return {"passed": False, "checks": checks}, None
    try:
        market = market.for_universe(cls.universe)   # crypto pairs run on the 24/7 calendar
    except MarketError as exc:
        checks.append(_check("data_coverage", False, str(exc)))
        checks += [_skip(n, "data_coverage failed") for n in RUNTIME_CHECKS[3:]]
        return {"passed": False, "checks": checks}, None
    checks.append(check_data_coverage(cls, market))
    if checks[-1]["passed"]:
        checks.append(check_weights_sane(cls, market))
        checks.append(check_deterministic(cls, market))
        checks.append(check_no_mutation(cls, market))
    else:
        checks += [_skip(n, "data_coverage failed") for n in RUNTIME_CHECKS[3:]]
    passed = all(c["passed"] for c in checks)
    return {"passed": passed, "checks": checks}, (cls if passed else None)


def validate_meta_only(entry: StrategyEntry) -> dict:
    """Report for a ``not_replicable`` strategy: only meta_schema (its code, if any, is never run)."""
    chk = check_meta_schema(entry)
    return {"passed": chk["passed"], "checks": [chk]}


def _crashed(detail: str) -> dict:
    return {"passed": False, "checks": [_check("validation", False, detail)]}


def validate_folder(path: str | Path, market: MarketData | None = None) -> dict:
    """Validate one strategy folder (meta.json + strategy.py). Never raises.

    Returns the same ``{"passed", "checks"}`` report as :func:`validate` (only
    meta_schema for a ``not_replicable`` folder, as run.py does). A missing or
    unreadable meta.json or strategy.py, or a syntax error, is a failed check.
    If ``market`` is None, market data for ``Strategy.universe`` is loaded with
    :func:`engine.data.load_market` (no factors), but only once the static and
    interface checks have passed; a download error fails ``data_coverage``.
    """
    try:
        entry = load_entry(Path(path).resolve())
    except Exception as exc:  # e.g. strategy.py is not valid UTF-8
        return _crashed(f"cannot read {path}: {type(exc).__name__}: {exc}")
    try:
        if entry.status == "not_replicable":
            return validate_meta_only(entry)
        report, _ = validate(entry, market)
        if market is not None or not any(c["detail"] == f"skipped: {NO_MARKET}" for c in report["checks"]):
            return report
        try:
            cls = load_strategy_class(entry)  # safe: static checks passed
            universe = list(cls.universe)
            market = load_market(universe, with_factors=False,
                                 intraday_tickers=universe if cls.rebalance == "I" else None)
        except Exception as exc:
            checks = [_check(c["name"], False, f"market data could not be loaded: {type(exc).__name__}: {exc}")
                      if c["name"] == "data_coverage" else c for c in report["checks"]]
            return {"passed": False, "checks": checks}
        return validate(entry, market)[0]
    except Exception as exc:  # a bug in validation itself
        return _crashed(f"validation crashed: {type(exc).__name__}: {exc}")


def format_report(report: dict, title: str = "") -> str:
    """Readable PASS/FAIL list, one line per check, with an overall verdict first."""
    lines = [f"{title + ': ' if title else ''}{'PASS' if report['passed'] else 'FAIL'}"]
    lines += [f"  [{'PASS' if c['passed'] else 'FAIL'}] {c['name']}: {c['detail']}" for c in report["checks"]]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI: ``python -m engine.validate strategies/<id> [--json]``. Exit 0 if passed, else 1."""
    ap = argparse.ArgumentParser(prog="python -m engine.validate",
                                 description="Validate one strategy folder (writes nothing).")
    ap.add_argument("folder", help="strategy folder, e.g. strategies/<id> (a bare <id> also works)")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    folder = Path(args.folder)
    if not folder.is_dir() and (config.STRATEGIES_DIR / args.folder).is_dir():
        folder = config.STRATEGIES_DIR / args.folder
    report = validate_folder(folder)
    print(json.dumps(report, indent=2) if args.json else format_report(report, f"validation for {folder.name}"))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
