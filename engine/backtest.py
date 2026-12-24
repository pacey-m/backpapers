"""Event-loop backtest: one pass over a calendar's sessions, no look-ahead.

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
                + sum(h_i * carry_i,d-1) / P - financing / P * sum(|h_i|)
    h_i      <- h_i * (1 + r_i,d) / (1 + gross_d)       (holdings drift)
    net_d     = gross_d - cost_d                       (cost_d from step 2, if a trade executes at d's close)
with the calendar's settings (config.CALENDARS): P = sessions a year (252 NYSE and
futures, 365 crypto, 260 forex), borrow_spread (BORROW_SPREAD_BPS / CRYPTO_BORROW_SPREAD_BPS,
in bps; 0 for forex and futures), short_borrow (0 on NYSE; on crypto, shorts pay the
crypto borrow rate too) and financing (forex: the broker's rollover markup, on gross
exposure). carry_i,d-1 is the forex rollover rate r(base) - r(quote) known at the
previous close (engine/forex.py; zero elsewhere: futures carry is a signal only).

Futures rolls: when a futures ticker's continuous series moves to its next contract
at the close of d (market.rolls, engine/futures.py), cost_d also includes
``cost_bps / 1e4 * 2 * |h_i|`` on the position held after that close (the old
contract is sold and the new one bought), and the trade counts in turnover.

Calendars
---------
A strategy runs on the calendar of its universe (calendar.calendar_of): NYSE
sessions, every UTC day for crypto pairs, every weekday for currency pairs, or
NYSE sessions with futures settings for futures (``market.for_universe``). A
"session" below is a row of that calendar.

Index universes
---------------
A universe with an index name ("SP500", engine/universe.py) is decided on the
stocks that are index members on the decision date and have a price that day,
plus its plain tickers. ``prices`` then has one column per such ticker; a member
may lack prices in the early rows of the window (a recent listing), so it can hold
NaN there. Positions in stocks that have left the index are sold by the next
executed order. A held stock whose prices stop (delisted after a takeover or a
bankruptcy) is closed at its last price: it earns nothing more and its value
becomes cash. An order for a stock that has no price on the execution day is
not filled (that weight stays in cash).

Decision dates
--------------
* Every session whose flag matches ``rebalance``: "D" every session,
  "W" ``is_week_end``, "M" ``is_month_end``;
* PLUS one forced initial decision at session ``t0 = f - 1 - EXEC_LAG`` where f is
  the first session on/after OOS_START. It executes at the close of f - 1, so the
  portfolio is already invested when reporting starts and the initial purchase
  cost falls before OOS_START.

Bankruptcy
----------
A short that rises far enough, or leverage, can lose more than the whole account.
The day the NAV would reach zero or less, that day's return is -100%, every
position is closed and nothing is traded any more (no strategy can come back from it).

A strategy that never holds a position over the whole backtest is an error, not a
result: its rules can never fire (:func:`check_traded`, called by library.run_one).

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
from engine import universe as uni
from engine.data import MarketData, MarketError
from engine.interface import BaseStrategy, Context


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
        calendar:  "nyse", "crypto" or "forex" (the sessions the series are indexed by)
        periods_per_year: sessions a year on that calendar (annualisation)
        start_note: why the backtest starts after OOS_START (a late start), else None
        state:     the portfolio config.RESUME_SESSIONS sessions before the end: {"date": that
                   session, "h": {ticker: post-trade weight}, "entry": {ticker: session the
                   position opened}}. :func:`extend_backtest` goes on from there.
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
    state: dict | None = None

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

    An index universe (market.members set) adds no late start: its members come and
    go. Its prices start at config.UNIVERSE_DATA_START, and the first decision's
    window must not reach before that.
    """
    prices = market.prices
    index = prices.index
    f = first_oos_index(index, oos_start)
    names, plain = uni.split_universe(universe)
    start, note = index[f], None
    firsts = {}
    for t in plain:
        if t not in prices.columns or prices[t].isna().all():
            raise StrategyError(f"no price data for {t}")
        firsts[t] = int(index.get_loc(prices[t].first_valid_index()))
    if plain:
        late = max(plain, key=lambda t: firsts[t])
        p = firsts[late]
        need = p + int(lookback) + config.EXEC_LAG
        if need > f:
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
            start, note = index[need], (f"{late} is priced only from {first_px} and the strategy needs {lookback} "
                                        f"sessions of its prices before the first trade")
    if names:
        if market.members is None:
            raise StrategyError(f"no {names[0]} data was loaded")
        cols = list(market.members.columns)
        any_px = prices[cols].notna().any(axis=1).to_numpy() if cols else np.zeros(len(index), bool)
        if not any_px.any():
            raise StrategyError(f"no {names[0]} prices")
        first_row = int(np.argmax(any_px))
        t0 = initial_decision_index(index, start)
        if t0 - int(lookback) + 1 < first_row:
            room = t0 - first_row + 1
            raise StrategyError(f"{names[0]} prices start {index[first_row]:%Y-%m-%d} (Alpaca's free history); "
                                f"lookback {lookback} reaches back further, so use a lookback of at most {room}")
    return start, note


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


def universe_rows(market: MarketData, universe: list[str], columns: list[str]):
    """A function ``at(i) -> (tickers, positions in columns)``: what the strategy trades at row ``i``.

    For a plain universe that is always the universe. With an index (market.members
    set) it is the plain tickers plus the members on row i that have a price that day.
    """
    _, plain = uni.split_universe(universe)
    col_pos = {t: k for k, t in enumerate(columns)}
    ppos = [col_pos[t] for t in plain]
    if market.members is None:
        return lambda i: (list(plain), list(ppos))
    mcols = [t for t in market.members.columns if t in col_pos]
    marr = market.members[mcols].to_numpy(bool)
    priced = market.prices[mcols].notna().to_numpy()
    mpos = np.array([col_pos[t] for t in mcols], dtype=int)

    def at(i: int) -> tuple[list[str], list[int]]:
        sel = np.nonzero(marr[i] & priced[i])[0]
        return list(plain) + [mcols[k] for k in sel], list(ppos) + mpos[sel].tolist()
    return at


def context_for(market: MarketData, date: pd.Timestamp, tickers: list[str]) -> Context:
    """Calendar flags for ``date`` plus the carry of ``tickers`` known at that close
    (forex: rollover rate; futures: roll yield, left out where unknown)."""
    ctx = cal.context_at(market.cal, date)
    if market.carry is not None:
        row = market.carry.loc[pd.Timestamp(date)]
        ctx = dataclasses.replace(ctx, carry={t: float(row[t]) for t in tickers
                                              if t in row.index and pd.notna(row[t])})
    return ctx


def price_window(market: MarketData, universe: list[str], i: int, lookback: int) -> pd.DataFrame:
    """The exact prices a strategy sees at decision row ``i`` (a fresh copy)."""
    tickers, _ = universe_rows(market, universe, list(market.prices.columns))(i)
    return market.prices[tickers].iloc[max(0, i - lookback + 1): i + 1].copy()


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
            shown = universe if len(universe) <= 20 else f"(today's {len(universe)} tickers: the columns of prices)"
            raise StrategyError(f"{date:%Y-%m-%d}: weight for {t!r}, which is not in universe {shown}")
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
    kept: tuple | None = None         # (row, weights, row each position was opened): see simulate(keep_from)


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
             decide=(), strategy: BaseStrategy | None = None, entry0=None, keep_from: int | None = None) -> SimPath:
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

    With ``keep_from`` the portfolio config.RESUME_SESSIONS rows before the end (but not
    before that row) is returned in ``kept``.

    With an index universe (market.members), the tradable tickers change from row
    to row (:func:`universe_rows`), and a held member whose prices stop is closed
    at its last price (module docstring).
    """
    missing = [t for t in columns if t not in market.prices.columns]
    if missing:
        raise StrategyError(f"no price data for {missing}")
    universe = list(strategy.universe) if strategy is not None else []
    px = market.prices[columns]
    index, n, m = px.index, len(px), len(columns)
    arr = px.to_numpy(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        rets = np.vstack([np.full((1, m), np.nan), arr[1:] / arr[:-1] - 1.0])
    rf = market.rf.reindex(index).to_numpy(float)
    per = market.periods_per_year
    spread = market.spec["borrow_spread_bps"] / 1e4 / per
    short_rate = market.spec["short_borrow_bps"] / 1e4 / per
    financing = market.spec.get("financing_spread_bps", 0.0) / 1e4 / per
    carry = (market.carry.reindex(index=index, columns=columns).fillna(0.0).to_numpy(float) / per
             if market.carry is not None and market.spec.get("credit_carry", False) else None)
    rolls = (market.rolls.reindex(index=index, columns=columns).fillna(False).to_numpy(bool)
             if market.rolls is not None and market.spec.get("roll_cost", False) else None)
    dyn = (np.isin(np.asarray(columns, dtype=object), np.asarray(list(market.members.columns), dtype=object))
           if market.members is not None else np.zeros(m, dtype=bool))
    rows_at = universe_rows(market, universe, columns) if strategy is not None else None
    decide = set(decide)
    lo = min(decide | {start})

    h = np.asarray(h0, dtype=float).copy()
    if entry0 is None:
        entry = np.where(h != 0, start, -1)
    else:
        entry = np.where(h != 0, np.asarray(entry0, dtype=int), -1)
        entry = np.where((h != 0) & (entry < 0), start, entry)
    pending: dict[int, np.ndarray] = {}
    out = SimPath(np.zeros(n), np.zeros(n), np.zeros(n), np.zeros((n, m)), list(columns))
    out.holdings[start] = h
    keep = max(keep_from, n - 1 - config.RESUME_SESSIONS) if keep_from is not None else -1
    for i in range(lo, n):
        if i > start:
            # 1) earn the day's return on holdings from the previous close, then drift
            r = rets[i]
            held = h != 0
            no_px = held & np.isnan(r)
            if no_px.any():
                if (no_px & ~dyn).any():
                    bad = [columns[k] for k in np.where(no_px & ~dyn)[0]]
                    raise StrategyError(f"{index[i]:%Y-%m-%d}: no price for held ticker(s) {bad}")
            r = np.where(held & ~no_px, r, 0.0)
            cash = 1.0 - h.sum()
            g = (float(h @ r) + cash * (rf[i] + (spread if cash < 0 else 0.0))
                 - short_rate * float(-h[h < 0].sum()) - financing * float(np.abs(h).sum()))
            if carry is not None:
                g += float(h @ carry[i - 1])
            h = h * (1.0 + r) / (1.0 + g) if g > -1.0 else np.zeros(m)
            if no_px.any():   # index member without prices any more: closed at its last price, now cash
                h = np.where(no_px, 0.0, h)
                entry = np.where(no_px, -1, entry)
            # 2) execute an order decided EXEC_LAG sessions ago
            if i in pending:
                target = pending.pop(i)
                target = np.where(np.isnan(target), h, target)   # NaN = keep the drifted weight
                target = np.where(dyn & np.isnan(arr[i]), 0.0, target)   # no price today: not filled
                trade = float(np.abs(target - h).sum())
                out.trade[i], out.cost[i] = trade, cost_bps / 1e4 * trade
                new, old = np.sign(target), np.sign(h)
                entry = np.where(new == 0, -1, np.where(new != old, i, entry))
                h = target.copy()
            if rolls is not None and rolls[i].any():
                # futures roll at this close: sell the old contract and buy the next one
                rolled = 2.0 * float(np.abs(h[rolls[i]]).sum())
                out.trade[i] += rolled
                out.cost[i] += cost_bps / 1e4 * rolled
            if g - out.cost[i] <= -1.0:   # bankrupt: nothing left to trade with
                out.gross[i] = out.cost[i] - 1.0
                if keep_from is not None and out.kept is None:
                    out.kept = (i, np.zeros(m), np.full(m, -1))
                break
            out.gross[i], out.holdings[i] = g, h
        if i == keep:
            out.kept = (i, h.copy(), entry.copy())
        # 3) decide at today's close
        if i in decide:
            tickers, pos = rows_at(i)
            window = px[tickers].iloc[max(0, i - int(strategy.lookback) + 1): i + 1].copy()
            fixed = [t for t, k in zip(tickers, pos) if not dyn[k]]
            if window[fixed].isna().to_numpy().any():
                bad = [t for t in fixed if window[t].isna().any()]
                raise StrategyError(f"{index[i]:%Y-%m-%d}: missing prices for {bad} in the {strategy.lookback}-session "
                                    f"lookback window (a gap in the data, or before the ticker's first price)")
            held = [(t, k) for t, k in zip(tickers, pos) if h[k] != 0]
            ctx = dataclasses.replace(
                context_for(market, index[i], tickers),
                holdings={t: float(h[k]) for t, k in held},
                entry_date={t: index[entry[k]] for t, k in held},
                entry_price={t: float(arr[entry[k], k]) for t, k in held})
            try:
                w = strategy.weights(window, ctx)
            except Exception as exc:
                tb = traceback.format_exception_only(type(exc), exc)[-1].strip()
                raise StrategyError(f"{index[i]:%Y-%m-%d}: weights() raised {tb}") from exc
            target = np.zeros(m)   # columns outside today's universe are sold
            for k, x in zip(pos, check_weights(w, tickers, index[i], h[pos])):
                target[k] = x
            pending[i + config.EXEC_LAG] = target
    return out


def check_traded(result: BacktestResult) -> BacktestResult:
    """``result``, or a StrategyError if the strategy never traded and never held anything."""
    if not (result.trades.to_numpy() != 0).any() and not (result.holdings.to_numpy() != 0).any():
        raise StrategyError(f"the strategy never took a position from {result.returns.index[0]:%Y-%m-%d} to "
                            f"{result.returns.index[-1]:%Y-%m-%d}: its entry conditions are never met together. "
                            "Check the rules for conditions that contradict each other and formulas for scaling errors")
    return result


def _state(path: SimPath, index: pd.DatetimeIndex) -> dict:
    """The kept portfolio as BacktestResult.state."""
    row, h, entry = path.kept
    held = np.nonzero(h)[0]
    return {"date": index[row], "h": {path.columns[k]: float(h[k]) for k in held},
            "entry": {path.columns[k]: index[int(entry[k])] for k in held if entry[k] >= 0}}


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
    _, plain = uni.split_universe(universe)
    missing = [t for t in plain if t not in market.prices.columns]
    if missing:
        raise StrategyError(f"no price data for {missing}")
    index = market.prices.index
    start, note = report_start(market, universe, int(strategy.lookback), oos_start)
    f = first_oos_index(index, start)
    decisions = decision_indices(market, strategy.rebalance, start)
    columns = list(market.prices.columns) if market.members is not None else plain
    path = simulate(market, columns, decisions[0], np.zeros(len(columns)), cost_bps, decisions, strategy, keep_from=f)

    sl = slice(f, len(index))
    dates = index[sl]
    gross = pd.Series(path.gross[sl], index=dates, name="gross")
    costs = pd.Series(path.cost[sl], index=dates, name="cost")
    holdings = pd.DataFrame(path.holdings[sl], index=dates, columns=columns)
    if market.members is not None:   # keep only the stocks that were ever held (an index has hundreds)
        holdings = holdings.loc[:, (holdings != 0).any(axis=0)]
    return BacktestResult(
        returns=(gross - costs).rename("ret"),
        gross=gross,
        costs=costs,
        trades=pd.Series(path.trade[sl], index=dates, name="trade"),
        holdings=holdings,
        rf=pd.Series(market.rf.reindex(index).to_numpy(float)[sl], index=dates, name="rf"),
        decisions=[index[i] for i in decisions],
        cost_bps=cost_bps,
        calendar=market.calendar,
        periods_per_year=market.periods_per_year,
        start_note=note,
        state=_state(path, index),
    )


def extend_backtest(strategy: BaseStrategy, market: MarketData, old: BacktestResult,
                    cost_bps: float) -> BacktestResult | None:
    """``old`` brought up to date with ``market``: the same result a full :func:`run_backtest`
    gives, for a fraction of the work (library.run_library).

    The caller must have checked that the data up to ``old.state["date"]`` is what ``old`` was
    computed on (library.MarketHasher.prefix); then every row up to it comes out the same. The
    simulation goes on from the portfolio of that session, deciding again at its close, and
    replaces everything after it. Returns None when it cannot (no state, an EXEC_LAG other than
    1, a different cost or calendar, a bankrupt account): the caller runs the full backtest instead.
    Raises StrategyError as run_backtest would.
    """
    state = old.state
    if state is None or config.EXEC_LAG != 1 or float(cost_bps) != float(old.cost_bps):
        return None
    if (old.returns.to_numpy() <= -1.0).any():
        return None
    try:
        market = market.for_universe(strategy.universe)
    except MarketError:
        return None
    if market.calendar != old.calendar:
        return None
    if strategy.rebalance == "I":
        from engine import intraday
        return intraday.extend_backtest(strategy, market, old, float(cost_bps))
    index = market.prices.index
    last = pd.Timestamp(state["date"])
    if last not in index or last not in old.returns.index:
        return None
    s, n = int(index.get_loc(last)), len(index)
    universe = list(strategy.universe)
    _, plain = uni.split_universe(universe)
    if any(t not in market.prices.columns for t in plain):
        return None
    columns = list(market.prices.columns) if market.members is not None else plain
    if any(t not in columns for t in state["h"]):
        return None
    h0 = np.array([state["h"].get(t, 0.0) for t in columns], dtype=float)
    entries = state.get("entry") or {}
    if any(pd.Timestamp(d) not in index for d in entries.values()):
        return None
    entry0 = [int(index.get_loc(pd.Timestamp(entries[t]))) if t in entries else -1 for t in columns]
    flags = rebalance_flags(market, strategy.rebalance)
    decide = [i for i in range(s, n) if flags[i]]
    path = simulate(market, columns, s, h0, cost_bps, decide, strategy, entry0, keep_from=s)

    sl = slice(s + 1, n)
    dates = index[sl]
    gross = pd.Series(path.gross[sl], index=dates, name="gross")
    costs = pd.Series(path.cost[sl], index=dates, name="cost")
    holdings = pd.DataFrame(path.holdings[sl], index=dates, columns=columns)
    holdings = pd.concat([old.holdings.loc[:last], holdings]).fillna(0.0)
    if market.members is not None:
        holdings = holdings.loc[:, (holdings != 0).any(axis=0)]
    holdings = holdings[[t for t in columns if t in holdings.columns]]
    f = int(index.get_loc(old.returns.index[0]))
    return BacktestResult(
        returns=pd.concat([old.returns.loc[:last], (gross - costs).rename("ret")]),
        gross=pd.concat([old.gross.loc[:last], gross]),
        costs=pd.concat([old.costs.loc[:last], costs]),
        trades=pd.concat([old.trades.loc[:last], pd.Series(path.trade[sl], index=dates, name="trade")]),
        holdings=holdings,
        rf=pd.Series(market.rf.reindex(index).to_numpy(float)[f:], index=index[f:], name="rf"),
        decisions=[d for d in old.decisions if d <= last] + [index[i] for i in decide if i > s],
        cost_bps=float(cost_bps),
        calendar=market.calendar,
        periods_per_year=market.periods_per_year,
        start_note=old.start_note,
        state=_state(path, index),
    )
