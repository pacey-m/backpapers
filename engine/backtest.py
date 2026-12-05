"""Event-loop backtest: one pass over NYSE sessions, no look-ahead.

Timeline for a decision at the close of session t (index i)
-----------------------------------------------------------
1. The strategy sees ``prices.iloc[max(0, i - lookback + 1) : i + 1]`` (a copy,
   universe columns only) and a :class:`Context` for t (calendar flags plus the
   positions held at t's close and their entry dates and prices), and returns
   target weights. ``None`` (for the whole portfolio or one ticker) means "keep
   as held".
2. The target is executed at the close of session ``i + EXEC_LAG``. Executing
   means the drifted holdings are replaced by the target weights; a kept ticker
   keeps its drifted weight. The trading cost
   ``cost_bps / 1e4 * sum|w_target - w_drifted|`` is subtracted from that
   day's return (a simplification: it is charged on start-of-day NAV).
3. From the next session on, the position earns asset returns.

Daily accounting on session d (holdings h are weights of NAV at the previous close)
    cash      = 1 - sum(h)
    cash_rate = rf_d                                   if cash >= 0  (rf_d = 0 by default: cash earns nothing)
              = rf_d + borrow_spread / P               if cash <  0 (leverage)
    gross_d   = sum(h_i * r_i,d) + cash * cash_rate - short_borrow / P * sum(|h_i| for h_i < 0)
    h_i      <- h_i * (1 + r_i,d) / (1 + gross_d)       (holdings drift)
    net_d     = gross_d - cost_d                       (cost_d from step 2, if a trade executes at d's close)
with the calendar's settings (config.CALENDARS): P = sessions a year (252 NYSE, 365
crypto), borrow_spread (BORROW_SPREAD_BPS / CRYPTO_BORROW_SPREAD_BPS, in bps) and
short_borrow (0 on NYSE; on crypto, shorts pay the crypto borrow rate too).

Calendars
---------
A strategy runs on the calendar of its universe (calendar.calendar_of): NYSE
sessions, or every UTC day for crypto pairs (``market.for_universe``). A
"session" below is a row of that calendar.

Decision dates
--------------
* Every session whose flag matches ``rebalance``: "D" every session,
  "W" ``is_week_end``, "M" ``is_month_end``;
* PLUS one forced initial decision at session ``t0 = f - 1 - EXEC_LAG`` where f is
  the first session on/after OOS_START. It executes at the close of f - 1, so the
  portfolio is already invested when reporting starts and the initial purchase
  cost falls before OOS_START.

Only sessions >= OOS_START are reported (CLAUDE.md rule 1). BacktestResult
refuses to hold earlier dates.

Late start
----------
If an instrument starts trading after DATA_START and too late to fill the
``lookback`` window before OOS_START (a coin launched in 2020, an ETF launched
in 2017), the backtest starts later instead: f becomes the first session at
which every instrument has ``lookback`` sessions of prices behind the initial
decision (:func:`report_start`). It must leave config.MIN_BACKTEST_YEARS of
backtest. The result's ``start_note`` says why it starts late.

Intraday strategies (rebalance "I") are simulated by engine/intraday.py on
minute data; :func:`run_backtest` hands them over and gets the same daily
BacktestResult back.
"""
from __future__ import annotations

import dataclasses
import math
import traceback
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config
from engine.data import MarketData, MarketError
from engine.interface import BaseStrategy


class StrategyError(Exception):
    """The strategy raised, returned something invalid, or lacks data. Message is shown on the site."""


@dataclass
class BacktestResult:
    """Output of :func:`run_backtest`. Every series is indexed by reported sessions (>= OOS_START).

    Attributes:
        returns:   net daily returns (after costs)
        gross:     daily returns before costs
        costs:     cost charged each day (fraction of NAV)
        trades:    traded notional each day, sum |w_target - w_drifted| (two-sided turnover)
        holdings:  post-trade, end-of-day weights (columns = universe)
        rf:        daily return earned by cash (zero unless config.RISK_FREE_TICKER is set)
        decisions: decision dates (including the forced initial one, which is before OOS_START)
        cost_bps:  cost per unit of traded notional used in this run
        calendar:  "nyse" or "crypto" (the sessions the series are indexed by)
        periods_per_year: sessions a year on that calendar (annualisation)
        start_note: why the backtest starts after OOS_START (a late start), else None
    """

    returns: pd.Series
    gross: pd.Series
    costs: pd.Series
    trades: pd.Series
    holdings: pd.DataFrame
    rf: pd.Series
    decisions: list[pd.Timestamp] = field(default_factory=list)
    cost_bps: float = config.DEFAULT_COST_BPS
    calendar: str = "nyse"
    periods_per_year: int = config.TRADING_DAYS
    start_note: str | None = None

    def __post_init__(self) -> None:
        first = pd.Timestamp(config.OOS_START)
        for name in ("returns", "gross", "costs", "trades", "holdings", "rf"):
            obj = getattr(self, name)
            if len(obj) and obj.index.min() < first:
                raise ValueError(f"BacktestResult.{name} contains dates before OOS_START {config.OOS_START}; "
                                 "returns before OOS_START must never be reported")

    @property
    def nav(self) -> pd.Series:
        """Growth of $1 (net), compounded from the first reported session."""
        return (1.0 + self.returns).cumprod()


def first_oos_index(index: pd.DatetimeIndex, oos_start: str | pd.Timestamp = config.OOS_START) -> int:
    """Position of the first session on/after ``oos_start`` (default OOS_START) in ``index``."""
    pos = int(index.searchsorted(pd.Timestamp(oos_start)))
    if pos >= len(index):
        raise StrategyError(f"no data on or after OOS_START {oos_start}")
    return pos


def initial_decision_index(index: pd.DatetimeIndex, oos_start: str | pd.Timestamp = config.OOS_START) -> int:
    """Index t0 of the forced initial decision (executes at the close before the first OOS session)."""
    t0 = first_oos_index(index, oos_start) - 1 - config.EXEC_LAG
    if t0 < 0:
        raise StrategyError("not enough sessions before OOS_START for the initial decision")
    return t0


def report_start(market: MarketData, universe: list[str], lookback: int,
                 oos_start: str = config.OOS_START) -> tuple[pd.Timestamp, str | None]:
    """First reported session of a daily strategy, and why it is late (None when it is not).

    Normally the first session on/after ``oos_start``. The initial decision needs
    ``lookback`` priced sessions, the first of them at row f - EXEC_LAG - lookback
    (f = first reported row). If the latest-starting instrument's first price p is
    after the first row of the data (it started trading inside the downloaded
    history) and too late for that, f moves to p + lookback + EXEC_LAG. At least
    config.MIN_BACKTEST_YEARS must remain after it.

    Raises StrategyError if an instrument has no prices, the late start leaves too
    little backtest, or the lookback is longer than the downloaded history allows
    (then move config.DATA_START earlier or reduce the lookback).
    """
    prices = market.prices
    index = prices.index
    f = first_oos_index(index, oos_start)
    firsts = {}
    for t in universe:
        if t not in prices.columns or prices[t].isna().all():
            raise StrategyError(f"no price data for {t}")
        firsts[t] = int(index.get_loc(prices[t].first_valid_index()))
    late = max(universe, key=lambda t: firsts[t])
    p = firsts[late]
    need = p + int(lookback) + config.EXEC_LAG
    if need <= f:
        return index[f], None
    if p == 0:
        raise StrategyError(f"lookback {lookback} needs {need - f} more sessions before {index[0]:%Y-%m-%d}; "
                            f"reduce lookback or move config.DATA_START earlier")
    first_px = f"{index[p]:%Y-%m-%d}"
    years = (len(index) - need) / market.periods_per_year
    if years < config.MIN_BACKTEST_YEARS:
        when = f"{index[need]:%Y-%m-%d}" if need < len(index) else "after today"
        raise StrategyError(f"{late} is priced only from {first_px}: with lookback {lookback} the backtest "
                            f"could start only {when}, leaving {max(years, 0.0):.1f} years "
                            f"(at least config.MIN_BACKTEST_YEARS = {config.MIN_BACKTEST_YEARS} needed)")
    return index[need], (f"{late} is priced only from {first_px} and the strategy needs {lookback} "
                         f"sessions of its prices before the first trade")


def rebalance_flags(market: MarketData, rebalance: str) -> np.ndarray:
    """Boolean per row of market.prices: True where ``rebalance`` schedules a decision."""
    flags = {"D": np.ones(len(market.cal), dtype=bool),
             "W": market.cal["is_week_end"].to_numpy(bool),
             "M": market.cal["is_month_end"].to_numpy(bool)}
    if rebalance not in flags:
        raise StrategyError(f"rebalance must be 'D', 'W' or 'M' here, got {rebalance!r}"
                            + (" (intraday strategies use engine/intraday.py)" if rebalance == "I" else ""))
    return flags[rebalance]


def decision_indices(market: MarketData, rebalance: str,
                     oos_start: str | pd.Timestamp = config.OOS_START) -> list[int]:
    """Row positions (in market.prices) at which ``weights`` is called (``oos_start``: the first reported date)."""
    t0 = initial_decision_index(market.prices.index, oos_start)
    f = rebalance_flags(market, rebalance)
    return [t0] + [i for i in range(t0 + 1, len(market.prices)) if f[i]]


def price_window(market: MarketData, universe: list[str], i: int, lookback: int) -> pd.DataFrame:
    """The exact prices a strategy sees at decision row ``i`` (a fresh copy)."""
    return market.prices[universe].iloc[max(0, i - lookback + 1): i + 1].copy()


def check_weights(w, universe: list[str], date, held=None) -> np.ndarray:
    """Validate a weights() return value and convert it to a vector in universe order.

    ``None`` (the whole return value, or one ticker's value) means "keep as held"
    and comes back as NaN. ``held`` (universe order, zeros if omitted) values the
    kept positions for the leverage check. Raises StrategyError with an actionable
    message if anything is wrong.
    """
    if w is None:
        return np.full(len(universe), np.nan)
    if not isinstance(w, dict):
        raise StrategyError(f"{date:%Y-%m-%d}: weights() must return a dict or None, got {type(w).__name__}")
    pos = {t: k for k, t in enumerate(universe)}
    vec = np.zeros(len(universe))
    for t, x in w.items():
        if t not in pos:
            raise StrategyError(f"{date:%Y-%m-%d}: weight for {t!r}, which is not in universe {universe}")
        if x is None:
            vec[pos[t]] = np.nan
            continue
        if isinstance(x, bool) or not isinstance(x, (int, float, np.integer, np.floating)):
            raise StrategyError(f"{date:%Y-%m-%d}: weight for {t} is {type(x).__name__}, expected a float or None")
        if not math.isfinite(float(x)):
            raise StrategyError(f"{date:%Y-%m-%d}: weight for {t} is {x} (must be finite)")
        vec[pos[t]] = float(x)
    held = np.zeros(len(universe)) if held is None else np.asarray(held, dtype=float)
    gross = float(np.abs(np.where(np.isnan(vec), held, vec)).sum())
    if gross > config.MAX_GROSS_LEVERAGE + 1e-9:
        raise StrategyError(f"{date:%Y-%m-%d}: gross exposure {gross:.3f} exceeds MAX_GROSS_LEVERAGE "
                            f"{config.MAX_GROSS_LEVERAGE}; scale weights down")
    return vec


@dataclass
class SimPath:
    """Raw output of :func:`simulate`: one entry per row of market.prices (zeros outside the run)."""

    gross: np.ndarray      # (n,) return before costs
    cost: np.ndarray       # (n,) cost charged
    trade: np.ndarray      # (n,) traded notional
    holdings: np.ndarray   # (n, len(columns)) post-trade end-of-day weights
    columns: list[str]


def entry_rows(history: pd.DataFrame, columns: list[str], index: pd.DatetimeIndex) -> list[int]:
    """Row in ``index`` of the session that opened each position held on ``history``'s last row.

    ``history`` holds end-of-day weights (dates x tickers, missing = 0). A position's
    entry is the first session of its unbroken run of same-sign weights; a run that
    reaches back to history's first row starts there. -1 for tickers not held.
    """
    out = []
    for t in columns:
        if t not in history.columns or not len(history):
            out.append(-1)
            continue
        s = np.sign(history[t].fillna(0.0).to_numpy(float))
        if s[-1] == 0:
            out.append(-1)
            continue
        breaks = np.nonzero(s != s[-1])[0]
        first = int(breaks[-1]) + 1 if len(breaks) else 0
        out.append(int(index.searchsorted(history.index[first])))
    return out


def simulate(market: MarketData, columns: list[str], start: int, h0, cost_bps: float,
             decide=(), strategy: BaseStrategy | None = None, entry0=None) -> SimPath:
    """The event loop shared by the backtest and the live ledger.

    ``h0`` are the post-trade weights (in ``columns`` order) at the close of row
    ``start``. Every later row earns its return on the previous close's holdings,
    drifts, then executes the order decided EXEC_LAG rows earlier. ``decide`` is
    the set of rows at which ``strategy.weights`` is called (rows before ``start``
    are allowed: their orders execute after ``start``). The strategy only ever
    sees its own universe, which must be a subset of ``columns``; columns outside
    it are sold by the next executed order.

    ``entry0`` gives, per column, the row at which the ``h0`` position was opened
    (see :func:`entry_rows`; -1 = not held). Omitted, held positions count as
    opened at ``start``. Entries feed ``ctx.entry_date`` / ``ctx.entry_price``.
    """
    missing = [t for t in columns if t not in market.prices.columns]
    if missing:
        raise StrategyError(f"no price data for {missing}")
    universe = list(strategy.universe) if strategy is not None else []
    col_pos = {t: k for k, t in enumerate(columns)}
    px = market.prices[columns]
    index, n, m = px.index, len(px), len(columns)
    arr = px.to_numpy(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        rets = np.vstack([np.full((1, m), np.nan), arr[1:] / arr[:-1] - 1.0])
    rf = market.rf.reindex(index).to_numpy(float)
    spread = market.spec["borrow_spread_bps"] / 1e4 / market.periods_per_year
    short_rate = market.spec["short_borrow_bps"] / 1e4 / market.periods_per_year
    decide = set(decide)
    lo = min(decide | {start})

    h = np.asarray(h0, dtype=float).copy()
    if entry0 is None:
        entry = np.where(h != 0, start, -1)
    else:
        entry = np.where(h != 0, np.asarray(entry0, dtype=int), -1)
        entry = np.where((h != 0) & (entry < 0), start, entry)
    uni_pos = [col_pos[t] for t in universe]
    pending: dict[int, np.ndarray] = {}
    out = SimPath(np.zeros(n), np.zeros(n), np.zeros(n), np.zeros((n, m)), list(columns))
    out.holdings[start] = h
    for i in range(lo, n):
        if i > start:
            # 1) earn the day's return on holdings from the previous close, then drift
            r = rets[i]
            held = h != 0
            if np.isnan(r[held]).any():
                bad = [columns[k] for k in np.where(held & np.isnan(r))[0]]
                raise StrategyError(f"{index[i]:%Y-%m-%d}: no price for held ticker(s) {bad}")
            r = np.where(held, r, 0.0)
            cash = 1.0 - h.sum()
            g = (float(h @ r) + cash * (rf[i] + (spread if cash < 0 else 0.0))
                 - short_rate * float(-h[h < 0].sum()))
            h = h * (1.0 + r) / (1.0 + g)
            # 2) execute an order decided EXEC_LAG sessions ago
            if i in pending:
                target = pending.pop(i)
                target = np.where(np.isnan(target), h, target)   # NaN = keep the drifted weight
                trade = float(np.abs(target - h).sum())
                out.trade[i], out.cost[i] = trade, cost_bps / 1e4 * trade
                new, old = np.sign(target), np.sign(h)
                entry = np.where(new == 0, -1, np.where(new != old, i, entry))
                h = target.copy()
            out.gross[i], out.holdings[i] = g, h
        # 3) decide at today's close
        if i in decide:
            window = px[universe].iloc[max(0, i - int(strategy.lookback) + 1): i + 1].copy()
            if window.isna().to_numpy().any():
                bad = window.columns[window.isna().any()].tolist()
                raise StrategyError(f"{index[i]:%Y-%m-%d}: missing prices for {bad} in the {strategy.lookback}-session "
                                    f"lookback window (a gap in the data, or before the ticker's first price)")
            held = [(t, k) for t, k in zip(universe, uni_pos) if h[k] != 0]
            ctx = dataclasses.replace(
                cal.context_at(market.cal, index[i]),
                holdings={t: float(h[k]) for t, k in held},
                entry_date={t: index[entry[k]] for t, k in held},
                entry_price={t: float(arr[entry[k], k]) for t, k in held})
            try:
                w = strategy.weights(window, ctx)
            except Exception as exc:
                tb = traceback.format_exception_only(type(exc), exc)[-1].strip()
                raise StrategyError(f"{index[i]:%Y-%m-%d}: weights() raised {tb}") from exc
            target = np.zeros(m)   # columns outside the universe are sold
            for k, x in zip(uni_pos, check_weights(w, universe, index[i], h[uni_pos])):
                target[k] = x
            pending[i + config.EXEC_LAG] = target
    return out


def run_backtest(strategy: BaseStrategy, market: MarketData, cost_bps: float | None = None,
                 oos_start: str = config.OOS_START) -> BacktestResult:
    """Simulate ``strategy`` on ``market`` and return the reported (>= OOS_START) results.

    Starts in cash at the forced initial decision t0 (see module docstring), later
    if an instrument started trading too late for the warm-up (:func:`report_start`).
    ``market`` may be the NYSE market: a crypto universe runs on ``market.crypto``.
    ``cost_bps`` defaults to the calendar's cost (config.CALENDARS).
    Raises StrategyError if the strategy raises, returns invalid weights, or a
    universe ticker has no price inside a window it needs.
    """
    try:
        market = market.for_universe(strategy.universe)
    except MarketError as exc:
        raise StrategyError(str(exc)) from exc
    cost_bps = float(market.spec["cost_bps"]) if cost_bps is None else float(cost_bps)
    if strategy.rebalance == "I":   # intraday: minute data and timed decisions (engine/intraday.py)
        from engine import intraday
        return intraday.run_backtest(strategy, market, cost_bps, oos_start)
    universe = list(strategy.universe)
    missing = [t for t in universe if t not in market.prices.columns]
    if missing:
        raise StrategyError(f"no price data for {missing}")
    index = market.prices.index
    start, note = report_start(market, universe, int(strategy.lookback), oos_start)
    f = first_oos_index(index, start)
    decisions = decision_indices(market, strategy.rebalance, start)
    path = simulate(market, universe, decisions[0], np.zeros(len(universe)), cost_bps, decisions, strategy)

    sl = slice(f, len(index))
    dates = index[sl]
    gross = pd.Series(path.gross[sl], index=dates, name="gross")
    costs = pd.Series(path.cost[sl], index=dates, name="cost")
    return BacktestResult(
        returns=(gross - costs).rename("ret"),
        gross=gross,
        costs=costs,
        trades=pd.Series(path.trade[sl], index=dates, name="trade"),
        holdings=pd.DataFrame(path.holdings[sl], index=dates, columns=universe),
        rf=pd.Series(market.rf.reindex(index).to_numpy(float)[sl], index=dates, name="rf"),
        decisions=[index[i] for i in decisions],
        cost_bps=cost_bps,
        calendar=market.calendar,
        periods_per_year=market.periods_per_year,
        start_note=note,
    )
