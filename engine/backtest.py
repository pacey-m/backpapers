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
   keeps its drifted weight. The trading cost (engine/costs.py: half the bid-ask
   spread plus commission, per ticker) is paid out of the NAV at that close.
3. From the next session on, the position earns asset returns.

Daily accounting on session d (holdings h are weights of NAV at the previous close)
    gross_d   = sum(h_i * r_i,d) + overnight(h)         (engine/costs.py: forex rollover, fees on
                                                         shorts, interest on borrowed cash)
    h_i      <- h_i * (1 + r_i,d) / (1 + gross_d)       (holdings drift)
    cost_d    = (1 + gross_d) * trading(change in h)    (if a trade executes at d's close)
    net_d     = gross_d - cost_d
Idle cash earns nothing.

Futures rolls: when a futures ticker's continuous series moves to its next contract
at the close of d (market.rolls, engine/futures.py), the position held after that
close is also traded twice (the old contract is sold and the new one bought).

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
If the prices start too late to fill the ``lookback`` window before OOS_START (a
coin launched in 2020, an ETF launched in 2017, or a signal that needs five years
of history), the backtest starts later instead: f becomes the first session at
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
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config, costs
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
        funding:   what the invested cash could have earned each day (engine/costs.py: funding)
        decisions: decision dates (including the forced initial one, which is before OOS_START)
        flat_bps:  the flat cost per unit traded this run was asked to use, None for the real ones
        calendar:  "nyse", "crypto", "forex" or "futures" (the sessions the series are indexed by)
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
    funding: pd.Series
    decisions: list[pd.Timestamp] = field(default_factory=list)
    flat_bps: float | None = None
    calendar: str = "nyse"
    periods_per_year: int = config.TRADING_DAYS
    start_note: str | None = None
    state: dict | None = None

    def __post_init__(self) -> None:
        first = pd.Timestamp(config.OOS_START)
        for name in ("returns", "gross", "costs", "trades", "holdings", "funding"):
            obj = getattr(self, name)
            if len(obj) and obj.index.min() < first:
                raise ValueError(f"BacktestResult.{name} contains dates before OOS_START {config.OOS_START}; "
                                 "returns before OOS_START must never be reported")

    @property
    def nav(self) -> pd.Series:
        """Growth of $1 (net), compounded from the first reported session."""
        return (1.0 + self.returns).cumprod()

    @property
    def cost_bps(self) -> float | None:
        """What a trade cost on average, in bps of its value (None if nothing was traded)."""
        traded = float(self.trades.sum())
        return float(self.costs.sum()) / traded * 1e4 if traded > 0 else None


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


def first_rows(market: MarketData, universe: list[str]) -> dict[str, int]:
    """{instrument: row of its first price}; an index universe counts as one. Raises StrategyError without prices."""
    prices = market.prices
    names, plain = uni.split_universe(universe)
    firsts = {}
    for t in plain:
        if t not in prices.columns or prices[t].isna().all():
            raise StrategyError(f"no price data for {t}")
        firsts[t] = int(prices.index.get_loc(prices[t].first_valid_index()))
    if names:
        if market.members is None:
            raise StrategyError(f"no {names[0]} data was loaded")
        cols = list(market.members.columns)
        any_px = prices[cols].notna().any(axis=1).to_numpy() if cols else np.zeros(len(prices), bool)
        if not any_px.any():
            raise StrategyError(f"no {names[0]} prices")
        firsts[names[0]] = int(np.argmax(any_px))
    return firsts


def window_length(market: MarketData, strategy) -> Callable[[int], int]:
    """How many sessions a daily ``strategy`` (or its class) sees at a decision row: its ``lookback``, or all
    since every instrument is priced (``expanding``)."""
    if not strategy.expanding:
        return lambda i: int(strategy.lookback)
    first = max(first_rows(market, list(strategy.universe)).values())
    return lambda i: i - first + 1


def report_start(market: MarketData, universe: list[str], lookback: int,
                 oos_start: str = config.OOS_START) -> tuple[pd.Timestamp, str | None]:
    """First reported session of a daily strategy, and why it is late (None when it is not).

    Normally the first session on/after ``oos_start``. The initial decision needs
    ``lookback`` priced sessions, the first of them at row f - EXEC_LAG - lookback
    (f = first reported row). If the latest-starting instrument's first price p comes
    too late for that (it started trading inside the downloaded history, or the lookback
    is longer than the history before ``oos_start``), f moves to p + lookback + EXEC_LAG.
    At least config.MIN_BACKTEST_YEARS must remain after it.

    An index universe (market.members set) counts as one instrument whose prices start at
    config.UNIVERSE_DATA_START: its members come and go.

    Raises StrategyError if an instrument has no prices or the late start leaves too
    little backtest.
    """
    index = market.prices.index
    f = first_oos_index(index, oos_start)
    firsts = first_rows(market, universe)
    late = max(firsts, key=lambda t: firsts[t])
    need = firsts[late] + int(lookback) + config.EXEC_LAG
    if need <= f:
        return index[f], None
    since = f"{index[firsts[late]]:%Y-%m-%d}"
    years = (len(index) - need) / market.periods_per_year
    if years < config.MIN_BACKTEST_YEARS:
        when = f"{index[need]:%Y-%m-%d}" if need < len(index) else "after today"
        raise StrategyError(f"{late} is priced only from {since}: with lookback {lookback} the backtest "
                            f"could start only {when}, leaving {max(years, 0.0):.1f} years "
                            f"(at least config.MIN_BACKTEST_YEARS = {config.MIN_BACKTEST_YEARS} needed)")
    return index[need], (f"{late} is priced only from {since} and the strategy needs {lookback} "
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


def context_for(market: MarketData, date: pd.Timestamp, tickers: list[str], strategy=None) -> Context:
    """Calendar flags for ``date`` plus the carry of ``tickers`` known at that close, and at every one before it
    (forex: rollover rate; futures: roll yield, left out where unknown), and the daily bars of a ``strategy``
    that lists ``fields``."""
    ctx = cal.context_at(market.cal, date)
    if market.carry is not None:
        row = market.carry.loc[pd.Timestamp(date)]
        known = [t for t in tickers if t in row.index]
        ctx = dataclasses.replace(ctx, carry={t: float(row[t]) for t in known if pd.notna(row[t])},
                                  carry_history=market.carry.loc[:pd.Timestamp(date), known].copy())
    if market.accounts is not None:
        ctx = dataclasses.replace(ctx, accounts=market.accounts.at(date, [t for t in tickers if t in market.members.columns]))
    if strategy is not None and bar_fields(strategy):
        i = market.prices.index.get_loc(pd.Timestamp(date))
        ctx = dataclasses.replace(ctx, bars=market.bars.window(bar_fields(strategy), market.prices, tickers,
                                                               i, window_length(market, strategy)(i)))
    return ctx


def bar_fields(strategy) -> list[str]:
    """What a daily strategy (or its class) needs of the day's bar beyond the close."""
    return [f for f in strategy.fields if f != "close"] if strategy.rebalance != "I" else []


def check_bars(strategy, market: MarketData) -> None:
    """Raises StrategyError if the strategy needs daily bars that are missing."""
    if not bar_fields(strategy):
        return
    _, plain = uni.split_universe(strategy.universe)
    if market.bars is None:
        raise StrategyError(f"no daily {', '.join(bar_fields(strategy))} for {market.calendar} (only closes)")
    if gone := market.bars.missing(plain):
        raise StrategyError(f"no daily bars for {', '.join(gone[:10])}")
    if market.members is not None:
        now = list(market.members.columns[market.members.iloc[-1].to_numpy(bool)])
        gone = market.bars.missing(now)
        if len(gone) > (1 - config.UNIVERSE_MIN_COVERAGE) * len(now):
            raise StrategyError(f"no daily bars for {len(gone)} of the index's {len(now)} members")


def price_window(market: MarketData, strategy, i: int) -> pd.DataFrame:
    """The exact prices a strategy (or its class) sees at decision row ``i`` (a fresh copy)."""
    tickers, _ = universe_rows(market, list(strategy.universe), list(market.prices.columns))(i)
    return market.prices[tickers].iloc[max(0, i - window_length(market, strategy)(i) + 1): i + 1].copy()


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


def simulate(market: MarketData, columns: list[str], start: int, h0, flat_bps: float | None = None,
             decide=(), strategy: BaseStrategy | None = None, entry0=None, keep_from: int | None = None) -> SimPath:
    """The event loop shared by the backtest and the live ledger.

    ``h0`` are the post-trade weights (in ``columns`` order) at the close of row
    ``start``. Every later row earns its return on the previous close's holdings,
    drifts, then executes the order decided EXEC_LAG rows earlier. Costs are
    engine/costs.py's (``flat_bps`` overrides those of trading). ``decide`` is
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
    length = window_length(market, strategy) if strategy is not None else None
    arr = px.to_numpy(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        rets = np.vstack([np.full((1, m), np.nan), arr[1:] / arr[:-1] - 1.0])
    cost = costs.of(market, columns, flat_bps)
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
            g = float(h @ r) + cost.overnight(i, h)
            h = h * (1.0 + r) / (1.0 + g) if g > -1.0 else np.zeros(m)
            if no_px.any():   # index member without prices any more: closed at its last price, now cash
                h = np.where(no_px, 0.0, h)
                entry = np.where(no_px, -1, entry)
            # 2) execute an order decided EXEC_LAG sessions ago, and roll futures
            traded = np.zeros(m)
            if i in pending:
                target = pending.pop(i)
                target = np.where(np.isnan(target), h, target)   # NaN = keep the drifted weight
                target = np.where(dyn & np.isnan(arr[i]), 0.0, target)   # no price today: not filled
                traded = np.abs(target - h)
                new, old = np.sign(target), np.sign(h)
                entry = np.where(new == 0, -1, np.where(new != old, i, entry))
                h = target.copy()
            traded = traded + cost.rolled(i, h)
            out.trade[i], out.cost[i] = traded.sum(), max(1.0 + g, 0.0) * cost.trading(traded)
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
            window = px[tickers].iloc[max(0, i - length(i) + 1): i + 1].copy()
            fixed = [t for t, k in zip(tickers, pos) if not dyn[k]]
            if window[fixed].isna().to_numpy().any():
                bad = [t for t in fixed if window[t].isna().any()]
                raise StrategyError(f"{index[i]:%Y-%m-%d}: missing prices for {bad} in the {length(i)}-session "
                                    f"lookback window (a gap in the data, or before the ticker's first price)")
            held = [(t, k) for t, k in zip(tickers, pos) if h[k] != 0]
            ctx = dataclasses.replace(
                context_for(market, index[i], tickers, strategy),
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
    Trades cost what engine/costs.py says, or ``cost_bps`` per unit if given.
    Raises StrategyError if the strategy raises, returns invalid weights, or a
    universe ticker has no price inside a window it needs.
    """
    try:
        market = market.for_universe(strategy.universe)
    except MarketError as exc:
        raise StrategyError(str(exc)) from exc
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
    invested = pd.Series(path.holdings.sum(axis=1), index=index)

    sl = slice(f, len(index))
    dates = index[sl]
    gross = pd.Series(path.gross[sl], index=dates, name="gross")
    paid = pd.Series(path.cost[sl], index=dates, name="cost")
    holdings = pd.DataFrame(path.holdings[sl], index=dates, columns=columns)
    if market.members is not None:   # keep only the stocks that were ever held (an index has hundreds)
        holdings = holdings.loc[:, (holdings != 0).any(axis=0)]
    return BacktestResult(
        returns=(gross - paid).rename("ret"),
        gross=gross,
        costs=paid,
        trades=pd.Series(path.trade[sl], index=dates, name="trade"),
        holdings=holdings,
        funding=costs.funding(market, invested)[sl],
        decisions=[index[i] for i in decisions],
        flat_bps=cost_bps,
        calendar=market.calendar,
        periods_per_year=market.periods_per_year,
        start_note=note,
        state=_state(path, index),
    )


def extend_backtest(strategy: BaseStrategy, market: MarketData, old: BacktestResult,
                    cost_bps: float | None = None) -> BacktestResult | None:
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
    if state is None or config.EXEC_LAG != 1 or cost_bps != old.flat_bps:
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
        return intraday.extend_backtest(strategy, market, old, cost_bps)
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
    invested = pd.Series(path.holdings.sum(axis=1), index=index)

    sl = slice(s + 1, n)
    dates = index[sl]
    gross = pd.Series(path.gross[sl], index=dates, name="gross")
    paid = pd.Series(path.cost[sl], index=dates, name="cost")
    holdings = pd.DataFrame(path.holdings[sl], index=dates, columns=columns)
    holdings = pd.concat([old.holdings.loc[:last], holdings]).fillna(0.0)
    if market.members is not None:
        holdings = holdings.loc[:, (holdings != 0).any(axis=0)]
    holdings = holdings[[t for t in columns if t in holdings.columns]]
    return BacktestResult(
        returns=pd.concat([old.returns.loc[:last], (gross - paid).rename("ret")]),
        gross=pd.concat([old.gross.loc[:last], gross]),
        costs=pd.concat([old.costs.loc[:last], paid]),
        trades=pd.concat([old.trades.loc[:last], pd.Series(path.trade[sl], index=dates, name="trade")]),
        holdings=holdings,
        funding=pd.concat([old.funding.loc[:last], costs.funding(market, invested)[sl]]),
        decisions=[d for d in old.decisions if d <= last] + [index[i] for i in decide if i > s],
        flat_bps=cost_bps,
        calendar=market.calendar,
        periods_per_year=market.periods_per_year,
        start_note=old.start_note,
        state=_state(path, index),
    )
