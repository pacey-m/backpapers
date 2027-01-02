"""Append-only live track record (CLAUDE.md rule 3).

Files (format in docs/RESULTS_FORMAT.md, "ledger/" section)
-----------------------------------------------------------
* ``ledger/registry.json``::

      {"<id>": {"live_start": "YYYY-MM-DD",
                "versions": [{"version": 1, "code_hash": "abc123def456", "from": "YYYY-MM-DD",
                              "settings": {"cost_bps": 1.0, "exec_lag": 1,
                                           "borrow_spread_bps": 150.0, "short_borrow_bps": 50.0}}]}}

  ``settings`` (see :func:`version_settings`) are the engine settings that move
  live returns besides strategy.py. Entries written before it existed have no
  ``settings`` and are compared on ``code_hash`` only.

* ``ledger/<id>.csv`` with columns ``date,version,ret,cost,nav,weights``.
  ``weights`` is a JSON object of post-trade holdings at that day's close.

How tracking works (see :func:`track_strategy`, called by track.py after the close)
-----------------------------------------------------------------------------------
1. First time a strategy is seen: register it with ``live_start`` = the last
   completed session by the clock (``market.clock_end``; later than the data's end
   when the data lags, e.g. the futures vault while its top-up is off: rows then
   follow once newer data arrives), version 1, and create its CSV with only a header. No row
   is written for live_start itself; NAV is 1.0 at its close, holding the
   portfolio the backtest holds at that close.
2. Same version as last time: rows are simulated forward **from the last
   recorded holdings** (never re-derived from a fresh backtest), for every
   session after the last row. The code was frozen before those prices existed,
   so filling a missed day (an outage) with it is not a backfill.
3. strategy.py's hash or the settings changed: the new code cannot be credited
   with any session that has already closed. So
   * the old version is closed: the unrecorded sessions up to today are
     appended under the OLD version, holding the last recorded portfolio
     with no trades (its code is gone, so its own trades cannot be replayed);
   * the new version starts at the NEXT session (``from`` = first session after
     today by the clock, even when the data is older). Like the backtest, it makes a forced initial decision at today's
     close, executed at the close of ``from``, and pays the cost of moving from
     the recorded holdings to its target.

This module only ever opens CSVs in append mode. Rows are never rewritten.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd

from engine import backtest as bt
from engine import config
from engine import universe as uni
from engine.calendar import next_session
from engine.data import MarketData, MarketError
from engine.interface import BaseStrategy

COLUMNS = ["date", "version", "ret", "cost", "nav", "weights"]


class LedgerError(RuntimeError):
    """A record would have been changed instead of extended."""


def registry_path(ledger_dir: Path = config.LEDGER_DIR) -> Path:
    return Path(ledger_dir) / "registry.json"


def csv_path(ledger_dir: Path, sid: str) -> Path:
    return Path(ledger_dir) / f"{sid}.csv"


def version_settings(calendar: str = "nyse", intraday: bool = False) -> dict:
    """Settings besides strategy.py that change live returns. A change starts a new version.

    ``cost_bps`` is what a trade costs on top of half the ticker's bid-ask spread (which is measured
    once and kept, engine/costs.py). Intraday strategies also record the minute execution lag.
    (A key missing from an older registry entry is not counted as a change, see _what_changed.)
    """
    spec = config.CALENDARS[calendar]
    out = {"calendar": calendar, "exec_lag": int(config.EXEC_LAG)}
    out |= {k: float(spec[k]) for k in ("cost_bps", "borrow_spread_bps", "short_borrow_bps", "financing_spread_bps")}
    if intraday:
        out["intraday_exec_lag_min"] = int(config.INTRADAY_EXEC_LAG_MIN)
    return out


def read_registry(ledger_dir: Path = config.LEDGER_DIR) -> dict:
    """The registry dict ({} if the file does not exist yet)."""
    p = registry_path(ledger_dir)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def write_registry(registry: dict, ledger_dir: Path = config.LEDGER_DIR) -> None:
    """Write registry.json (ids sorted, 2-space indent, LF line endings).

    Version entries keep their field order: version, code_hash, from, settings.
    """
    Path(ledger_dir).mkdir(parents=True, exist_ok=True)
    keys = ("version", "code_hash", "from", "settings")
    ordered = {sid: {"live_start": e["live_start"],
                     "versions": [{k: v[k] for k in keys if k in v} for v in e["versions"]]}
               for sid, e in sorted(registry.items())}
    text = json.dumps(ordered, indent=2) + "\n"
    with open(registry_path(ledger_dir), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


# --------------------------------------------------------------------------- #
# the daily run on several machines (track.py): each records its own strategies in a copy
# --------------------------------------------------------------------------- #
def copy_part(ids: list[str], part: Path, ledger_dir: Path = config.LEDGER_DIR) -> None:
    """Copy the records of strategies ``ids`` into the folder ``part``: one machine's share."""
    registry = read_registry(ledger_dir)
    write_registry({sid: registry[sid] for sid in ids if sid in registry}, part)
    for sid in ids:
        if csv_path(ledger_dir, sid).exists():
            csv_path(part, sid).write_bytes(csv_path(ledger_dir, sid).read_bytes())


def absorb_part(part: Path, ledger_dir: Path = config.LEDGER_DIR) -> int:
    """Take the records in ``part`` over into the ledger. Returns the number of CSVs that grew.

    Raises LedgerError, and changes nothing, if a record would be anything but longer: a row or a
    version that was already there must still be there, to the byte (CLAUDE.md rule 3).
    """
    registry, new = read_registry(ledger_dir), read_registry(part)
    grown = {}
    for sid, entry in new.items():
        old = registry.get(sid)
        if old is not None and (entry["live_start"] != old["live_start"]
                                or entry["versions"][:len(old["versions"])] != old["versions"]):
            raise LedgerError(f"{sid}: the registry entry was changed instead of extended")
        before = csv_path(ledger_dir, sid).read_bytes() if csv_path(ledger_dir, sid).exists() else b""
        after = csv_path(part, sid).read_bytes() if csv_path(part, sid).exists() else before
        if not after.startswith(before):
            raise LedgerError(f"{sid}: recorded rows were changed instead of new ones added")
        if after != before:
            grown[sid] = after
    Path(ledger_dir).mkdir(parents=True, exist_ok=True)
    for sid, content in grown.items():
        csv_path(ledger_dir, sid).write_bytes(content)
    if any(registry.get(sid) != entry for sid, entry in new.items()):
        write_registry(registry | new, ledger_dir)
    return len(grown)


def read_rows(ledger_dir: Path, sid: str) -> pd.DataFrame:
    """Ledger rows for one strategy, indexed by date (empty frame if none)."""
    p = csv_path(ledger_dir, sid)
    if not p.exists():
        return pd.DataFrame(columns=COLUMNS[1:], index=pd.DatetimeIndex([], name="date"))
    df = pd.read_csv(p, dtype={"weights": str})
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")


def last_weights(rows: pd.DataFrame) -> dict[str, float]:
    """Post-trade holdings recorded on the last row ({} if there are no rows)."""
    return {t: float(x) for t, x in json.loads(rows["weights"].iloc[-1]).items()} if len(rows) else {}


def held_tickers(ledger_dir: Path = config.LEDGER_DIR, ids: set[str] | None = None,
                 index_ids: set[str] | None = None) -> list[str]:
    """Tickers in the last recorded holdings of every registered strategy (or of ``ids`` only).

    track.py loads their prices too, so a ticker dropped from a strategy's
    universe can still be valued (and sold) on the next live session. ``index_ids`` are
    the strategies on an index, whose stocks are left out: they are priced with the index.
    """
    out: set[str] = set()
    for sid in read_registry(ledger_dir):
        if ids is not None and sid not in ids:
            continue
        held = set(last_weights(read_rows(ledger_dir, sid)))
        out |= held - uni.stored_stocks() if index_ids and sid in index_ids else held
    return sorted(out)


def version_on(reg_entry: dict, date: pd.Timestamp) -> int:
    """Version in force on ``date``: the latest version whose ``from`` <= date."""
    v = reg_entry["versions"][0]["version"]
    for ver in reg_entry["versions"]:
        if pd.Timestamp(ver["from"]) <= pd.Timestamp(date):
            v = ver["version"]
    return int(v)


def _fmt(x: float) -> str:
    return f"{float(x):.12g}"


def _weights_json(columns: list[str], h: np.ndarray) -> str:
    w = {t: float(f"{x:.10g}") for t, x in zip(columns, h) if abs(x) > 1e-10}
    return json.dumps(w, sort_keys=True, separators=(",", ":"))


def _append(ledger_dir: Path, sid: str, rows: list[list[str]]) -> None:
    """Append rows (writing the header first if the file is new). Append mode only."""
    p = csv_path(ledger_dir, sid)
    Path(ledger_dir).mkdir(parents=True, exist_ok=True)
    new = not p.exists()
    with open(p, "a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        if new:
            w.writerow(COLUMNS)
        w.writerows(rows)


def _rows(path: bt.SimPath, index: pd.DatetimeIndex, start: int, version: int, nav: float,
          last: int | None = None, entry: dict | None = None) -> list[list[str]]:
    """CSV rows for every simulated session after ``start`` (through ``last``), NAV chained from ``nav``.

    With the registry ``entry``, each row carries the version in force on its date
    (:func:`version_on`): when data arrives late, the sessions before a new version's
    ``from`` belong to the old one (held, no trades).
    """
    out = []
    for i in range(start + 1, (len(index) - 1 if last is None else last) + 1):
        r = path.gross[i] - path.cost[i]
        nav *= 1.0 + r
        v = version_on(entry, index[i]) if entry is not None else version
        out.append([f"{index[i]:%Y-%m-%d}", str(v), _fmt(r), _fmt(path.cost[i]), _fmt(nav),
                    _weights_json(path.columns, path.holdings[i])])
    return out


def position_history(rows: pd.DataFrame, result: bt.BacktestResult, live_start: str) -> pd.DataFrame:
    """End-of-day holdings up to the last recorded session, used to date position entries.

    The backtest's holdings up to ``live_start`` followed by the ledger's recorded
    weights. Entry dates are always rebuilt from this (nothing extra is stored),
    so ``ctx.entry_date`` / ``ctx.entry_price`` in live tracking match what the
    recorded rows show.
    """
    before = result.holdings.loc[:pd.Timestamp(live_start)]
    if not len(rows):
        return before
    recorded = pd.DataFrame([json.loads(w) for w in rows["weights"]], index=rows.index, dtype=float)
    return pd.concat([before, recorded]).fillna(0.0)


def _what_changed(latest: dict, code_hash: str, settings: dict) -> str:
    parts = ["code"] if latest["code_hash"] != code_hash else []
    old = latest.get("settings") or {}
    parts += [f"{k} {old.get(k)} -> {v}" for k, v in settings.items() if k in old and old[k] != v]
    return ", ".join(parts)


def track_strategy(registry: dict, sid: str, code_hash: str, strategy: BaseStrategy, market: MarketData,
                   result: bt.BacktestResult,
                   ledger_dir: Path = config.LEDGER_DIR) -> tuple[int, str]:
    """Register / version / append one strategy (rules in the module docstring).

    Mutates ``registry`` in place (the caller writes it back) only after every
    row has been computed, so a StrategyError leaves both registry and CSV as
    they were.

    Args:
        registry: the dict from read_registry.
        sid: strategy id.
        code_hash: hash of the current strategy.py (engine.loader.code_hash).
        strategy: an instance of the current Strategy class (already validated).
        market: current market data; ``market.end`` is the last completed session.
        result: the backtest of the current code on ``market`` (used only for the
            starting portfolio of a version-1 ledger that has no rows yet).

    Returns (number of rows appended, human-readable note). ``market`` may be the
    NYSE market: a crypto strategy is tracked on ``market.crypto`` (every UTC day).
    """
    held = last_weights(read_rows(ledger_dir, sid)) if sid in registry else {}
    try:
        whole, market = market, market.for_universe(strategy.universe)
        dropped = sorted(t for t in held if t not in market.prices.columns and t in whole.prices.columns)
        if dropped:    # funds an index strategy still holds but no longer trades: priced until they are sold
            market = whole.for_universe([*strategy.universe, *dropped])
    except MarketError as exc:
        raise bt.StrategyError(str(exc)) from exc
    end = pd.Timestamp(market.end)
    # The last session that has closed by now. Later than `end` when the data lags (the
    # futures vault while its top-up is off): a new strategy or version starts after it, so
    # it is never credited with a session that closed before it existed.
    now_end = max(end, pd.Timestamp(market.clock_end)) if market.clock_end is not None else end
    settings = version_settings(market.calendar, strategy.rebalance == "I")
    if sid not in registry:
        start = f"{now_end:%Y-%m-%d}"
        registry[sid] = {"live_start": start,
                         "versions": [{"version": 1, "code_hash": code_hash, "from": start, "settings": settings}]}
        _append(ledger_dir, sid, [])
        lag = f"; its data so far ends {end:%Y-%m-%d}, rows follow once it is newer" if now_end > end else ""
        return 0, f"registered, live from {start} (first row after that session){lag}"

    entry = registry[sid]
    rows = read_rows(ledger_dir, sid)
    if not csv_path(ledger_dir, sid).exists():
        _append(ledger_dir, sid, [])
    last_date = rows.index.max() if len(rows) else pd.Timestamp(entry["live_start"])
    nav = float(rows["nav"].iloc[-1]) if len(rows) else 1.0
    latest = entry["versions"][-1]
    version = int(latest["version"])
    index = market.prices.index
    start = int(index.get_loc(last_date)) if last_date <= end else None

    changed = _what_changed(latest, code_hash, settings)
    if changed:
        # Close the old version: hold its last recorded portfolio, no trades, through today.
        out = []
        if start is not None:
            cols = sorted(held)
            path = bt.simulate(market, cols, start, [held[t] for t in cols])
            out = _rows(path, index, start, version, nav)
        new_from = next_session(max(last_date, now_end), market.calendar)
        entry["versions"].append({"version": version + 1, "code_hash": code_hash,
                                  "from": f"{new_from:%Y-%m-%d}", "settings": settings})
        if out:
            _append(ledger_dir, sid, out)
        return len(out), (f"changed ({changed}): version {version + 1} from {new_from:%Y-%m-%d}; appended "
                          f"{len(out)} row(s) under version {version} (held, no trades)")

    if start is None or start == len(index) - 1:
        return 0, "appended 0 row(s)"
    universe = list(strategy.universe)
    if market.members is not None:   # an index universe: every stock that was ever a member
        universe = list(market.prices.columns)
    cols = universe + sorted(set(held) - set(universe))
    if len(rows):
        h0 = [held.get(t, 0.0) for t in cols]
    elif version == 1:  # first live session: start from the backtest's portfolio at live_start
        h0 = result.holdings.loc[last_date].reindex(cols).fillna(0.0).tolist()
    else:               # the code changed before any row was written: start in cash
        h0 = [0.0] * len(cols)
    history = position_history(rows, result, entry["live_start"])
    forced = int(index.searchsorted(pd.Timestamp(latest["from"]))) - 1 if version > 1 else -1
    if strategy.rebalance == "I":
        # Intraday: decisions from the close of `start` (or of the session before a new
        # version's `from`); rows only through the last session with minute data.
        from engine import intraday
        state = intraday.replay_entries(market, cols, history, start, h0, strategy)
        run = intraday.simulate(market, cols, start, h0, None, strategy, decide_from=max(start, forced),
                                entry0=state)
        out = _rows(run.path, index, start, version, nav, last=run.last_row, entry=entry)
        _append(ledger_dir, sid, out)
        return len(out), f"appended {len(out)} row(s)"
    entry0 = bt.entry_rows(history, cols, index)
    # Decisions whose orders execute after `start`; for a new version, none before its
    # forced initial decision at the session before `from`.
    first = max(0, start - config.EXEC_LAG + 1)
    flags = bt.rebalance_flags(market, strategy.rebalance)
    decide = {i for i in range(max(first, forced), len(index)) if flags[i]}
    if forced >= first:
        decide.add(forced)
    path = bt.simulate(market, cols, start, h0, None, decide, strategy, entry0=entry0)
    out = _rows(path, index, start, version, nav, entry=entry)
    _append(ledger_dir, sid, out)
    return len(out), f"appended {len(out)} row(s)"
