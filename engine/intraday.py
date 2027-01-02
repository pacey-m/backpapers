"""Intraday strategies (rebalance "I"): minute data, bars and the simulation.

Data model (:class:`IntradayData`)
---------------------------------
Regular-hours 1-minute bars per ticker, adjusted for splits and dividends
(engine/alpaca.py), on a complete minute grid: every NYSE session from
config.INTRADAY_DATA_START, every minute END from open + 1 minute to the close
(early closes included). A minute without a trade gets open = high = low =
close = the last price and volume 0; minutes before a session's first trade
get that trade's opening price. A few sessions in a row with no trades at all repeat the last close.

Prices "at" a time: offset 0 of a session is its opening price (the first
trade's open); offset k >= 1 is the close of the minute ending k minutes after
the open. A session therefore has ``minutes + 1`` price points.

Timeline of a session (simulate)
--------------------------------
1. Overnight: holdings from the previous close earn previous close -> open,
   plus or minus what holding them overnight pays or costs (engine/costs.py).
   Intraday leverage and shorts pay nothing, as with a broker's intraday margin.
2. At the open, the order decided at the previous session's "close" executes.
3. Each decision time t (minute offset k): first the order due at k executes,
   then ``weights`` is called with the bars ending at or before t, and its order
   executes at offset k + INTRADAY_EXEC_LAG_MIN; a "close" decision executes at
   the next session's open.
4. Between events holdings drift with prices. Each trade costs
   engine/costs.py's price for ``|w_target - w_current|``, out of the NAV at that moment.
5. Reported per session (same fields as the daily engine): net return close to
   close, cost (fraction of the previous close's NAV), gross = net + cost,
   traded notional, end-of-day holdings.

The backtest starts flat at the close of the last session before OOS_START (its
"close" decision, if any, trades at the first reported open), so no return or
cost before OOS_START is ever reported.

Crypto (calendar "crypto", engine/coinbase.py)
----------------------------------------------
Sessions are UTC days, 00:00 to 24:00 UTC (1,440 minutes); times are UTC. The
market never closes, so the data is ``continuous``: the next session's open
follows the close one minute later, and a "close" decision (24:00 UTC) fills one
minute into the next day (offset INTRADAY_EXEC_LAG_MIN), like any other decision.
Borrowing (leverage and, on crypto, short positions) is charged once a day on
the holdings at the day boundary.

Forex (calendar "forex", engine/dukascopy.py)
---------------------------------------------
Sessions are FX trading days, 17:00 to 17:00 New York time (1,440 minutes), times
in New York clock time. Like crypto the data is ``continuous`` (Tuesday opens
where Monday closed; Monday's open on Sunday 17:00 follows Friday's close, so the
weekend gap is earned overnight), and a "close" decision fills one minute into
the next session. The rollover (carry, engine/forex.py) and the broker's markup
are charged once a session on the holdings at the session boundary.
"""
from __future__ import annotations

import dataclasses
import logging
import traceback
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd

from engine import alpaca, config, costs, store
from engine import calendar as cal

log = logging.getLogger(__name__)

FIELDS = config.INTRADAY_FIELDS
MAX_QUIET = 5          # sessions in a row without any trade that repeat the last close
_AGG = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}


# --------------------------------------------------------------------------- #
# data
# --------------------------------------------------------------------------- #
@dataclass
class IntradayData:
    """Adjusted minute data for a set of tickers (see module docstring).

    Attributes:
        sessions:   index = session dates; columns ``open``, ``close`` (US Eastern for
                    stocks, UTC for crypto; tz-naive) and ``minutes`` (session length).
        raw:        per ticker, the raw minute bars (index = minute END time).
        factors:    per ticker, per session: (price multiplier, volume divisor).
        continuous: True for crypto (24/7: no overnight gap; see the module docstring).
    """

    sessions: pd.DataFrame
    raw: dict[str, pd.DataFrame]
    factors: dict[str, tuple[np.ndarray, np.ndarray]]
    continuous: bool = False
    _cache: dict = field(default_factory=dict, repr=False)

    @classmethod
    def from_minutes(cls, minutes: dict[str, pd.DataFrame], sessions: pd.DataFrame,
                     continuous: bool = False) -> "IntradayData":
        """Build from already adjusted minute bars (tests, synthetic data): all factors 1."""
        ones = (np.ones(len(sessions)), np.ones(len(sessions)))
        return cls(sessions, dict(minutes), {t: ones for t in minutes}, continuous)

    # -- minute grid -------------------------------------------------------- #
    def grid(self) -> tuple[pd.DatetimeIndex, np.ndarray, np.ndarray, np.ndarray]:
        """(minute END times, session position per minute, first minute row per session (+ total), offset 1..n)."""
        if "grid" not in self._cache:
            opens = self.sessions["open"].to_numpy("datetime64[ns]")
            n = self.sessions["minutes"].to_numpy(int)
            starts = np.concatenate([[0], np.cumsum(n)])
            sid = np.repeat(np.arange(len(n)), n)
            within = np.arange(starts[-1]) - starts[sid] + 1
            times = opens[sid] + within.astype("timedelta64[m]").astype("timedelta64[ns]")
            self._cache["grid"] = (pd.DatetimeIndex(times), sid, starts, within)
        return self._cache["grid"]

    def filled(self, ticker: str) -> dict[str, np.ndarray]:
        """Adjusted, gap-filled minute arrays (one per field) on the grid for ``ticker``."""
        key = ("filled", ticker)
        if key not in self._cache:
            idx, sid, _, _ = self.grid()
            n_rows = len(idx)
            arr = {f: np.full(n_rows, np.nan) for f in FIELDS}
            raw = self.raw[ticker]
            if len(raw):
                pos = idx.get_indexer(raw.index)
                ok = pos >= 0
                for f in FIELDS:
                    arr[f][pos[ok]] = raw[f].to_numpy(float)[ok]
            has = ~np.isnan(arr["close"])
            close = pd.Series(arr["close"]).groupby(sid).ffill().to_numpy()
            first_open = pd.Series(np.where(has, arr["open"], np.nan)).groupby(sid).transform("first").to_numpy()
            close = np.where(np.isnan(close), first_open, close)
            out = {"close": close,
                   "open": np.where(has, arr["open"], close),
                   "high": np.where(has, arr["high"], close),
                   "low": np.where(has, arr["low"], close),
                   "volume": np.where(has, arr["volume"], np.where(np.isnan(close), np.nan, 0.0))}
            px_mult, vol_div = self.factors[ticker]
            for f in ("open", "high", "low", "close"):
                out[f] = out[f] * px_mult[sid]
            out["volume"] = out["volume"] / vol_div[sid]
            self._carry_over(out)
            self._cache[key] = out
        return self._cache[key]

    def _carry_over(self, out: dict[str, np.ndarray]) -> None:
        """Up to MAX_QUIET sessions without any trade, between two with some, repeat the last close (volume 0),
        as daily closes do. Longer gaps stay empty."""
        _, _, starts, _ = self.grid()
        traded = np.nonzero(~np.isnan(out["close"][starts[:-1]]))[0]
        for a, b in zip(traded[:-1], traded[1:]):
            if 1 < b - a <= MAX_QUIET + 1:
                quiet = slice(starts[a + 1], starts[b])
                for f in ("open", "high", "low", "close"):
                    out[f][quiet] = out["close"][starts[a + 1] - 1]
                out["volume"][quiet] = 0.0

    def last_session(self, tickers: list[str]) -> int:
        """Position of the last session on which every ticker in ``tickers`` traded (-1 if none)."""
        _, _, starts, _ = self.grid()
        last = len(self.sessions) - 1
        for t in tickers:
            traded = np.nonzero(~np.isnan(self.filled(t)["open"][starts[:-1]]))[0]
            last = min(last, int(traded[-1]) if len(traded) else -1)
        return last

    def price_grid(self, columns: list[str]) -> tuple[np.ndarray, np.ndarray]:
        """Prices at every point of every session: (array [rows, columns], first row per session).

        Session s occupies rows ``first[s] .. first[s] + minutes[s]``: its opening
        price, then the close of each minute.
        """
        key = ("price_grid", tuple(columns))
        if key not in self._cache:
            _, sid, starts, _ = self.grid()
            n_sess = len(self.sessions)
            first = starts[:-1] + np.arange(n_sess)
            g = np.full((starts[-1] + n_sess, len(columns)), np.nan)
            minute_rows = np.arange(starts[-1]) + sid + 1
            for j, t in enumerate(columns):
                d = self.filled(t)
                g[minute_rows, j] = d["close"]
                g[first, j] = d["open"][starts[:-1]] if starts[-1] else np.nan
            self._cache[key] = (g, first)
        return self._cache[key]

    def bars(self, tickers: list[str], bar: str, fields: list[str]) -> pd.DataFrame:
        """Bars of size ``bar`` for ``tickers``, indexed by bar END time (see engine/interface.py)."""
        key = ("bars", tuple(tickers), bar, tuple(fields))
        if key not in self._cache:
            idx, sid, _, within = self.grid()
            opens = self.sessions["open"].to_numpy("datetime64[ns]")
            n = self.sessions["minutes"].to_numpy(int)
            k = config.INTRADAY_BARS[bar]
            if k is None:
                ends = self.sessions["close"].to_numpy("datetime64[ns]")[sid]
            else:
                off = np.minimum(((within - 1) // k + 1) * k, n[sid])
                ends = opens[sid] + off.astype("timedelta64[m]").astype("timedelta64[ns]")
            group = pd.DatetimeIndex(ends, name="time")
            frames = {}
            for f in fields:
                df = pd.DataFrame({t: self.filled(t)[f] for t in tickers})
                grouped = df.groupby(group)
                frames[f] = {"first": grouped.first, "max": grouped.max, "min": grouped.min,
                             "last": grouped.last, "sum": grouped.sum}[_AGG[f]]()
                if f == "volume":   # a session without trades has no volume either
                    frames[f] = frames[f].where(grouped.count() > 0)
                frames[f].columns = list(tickers)
            if list(fields) == ["close"]:
                out = frames["close"]
            else:
                out = pd.concat(frames, axis=1)
            out.index = pd.DatetimeIndex(out.index, name=None)
            self._cache[key] = out
        return self._cache[key]


#: calendar -> folder of its minute files (engine/store.py)
GROUPS = {cal.NYSE: "stocks", cal.CRYPTO: "crypto", cal.FOREX: "forex"}


def _root(ticker: str, end: pd.Timestamp, calendar: str):
    """The folder with ``ticker``'s minute bars: the vault, or the local one when the vault has none."""
    vault, group = store.vault(), GROUPS[calendar]
    return vault if vault is not None and store.has_minutes(vault, group, ticker, end) else store.local()


def prefetch(tickers: list[str], end: pd.Timestamp, calendar: str = cal.NYSE, fetch=None) -> list[str]:
    """Download the minute bars the vault does not have into the local folder. Returns the problems."""
    from engine import download

    mine = [t for t in sorted(set(tickers)) if _root(t, end, calendar) == store.local()]
    return download.minutes(store.local(), GROUPS[calendar], mine, end, fetch)


def load(tickers: list[str], end: pd.Timestamp, fetch=None, calendar: str = cal.NYSE) -> IntradayData:
    """Minute data for ``tickers`` through session ``end``: stored bars, downloaded first for a ticker
    the vault does not have (stocks: Alpaca, keys needed; crypto: Coinbase; forex: Dukascopy).

    A ticker that cannot be loaded is left out with a warning (strategies using it fail
    data_coverage). Raises RuntimeError if none could be loaded.
    """
    from engine import coinbase, dukascopy

    group = GROUPS[calendar]
    problems = prefetch(tickers, end, calendar, fetch)
    source, start = {cal.NYSE: (alpaca, config.INTRADAY_DATA_START),
                     cal.CRYPTO: (coinbase, config.CRYPTO_INTRADAY_DATA_START),
                     cal.FOREX: (dukascopy, config.FOREX_INTRADAY_DATA_START)}[calendar]
    sessions = source.session_times(start, end)
    raw, factors = {}, {}
    for t in sorted(set(tickers)):
        root = _root(t, end, calendar)
        bars = store.read_minutes(root, group, t)
        have = sessions
        if calendar == cal.FOREX and len(bars):       # never a half-filled session
            have = dukascopy.complete_sessions(sessions, store.minute_state(root, group)[t])
        daily = store.read_daily_factors(root, t) if calendar == cal.NYSE else None
        if not len(bars) or not len(have) or (calendar == cal.NYSE and daily is None):
            log.warning("no intraday data for %s", t)
            continue
        raw[t] = bars[(bars.index > have["open"].iloc[0]) & (bars.index <= have["close"].iloc[-1])]
        factors[t] = (price_factors(daily, sessions.index) if daily is not None else
                      (np.ones(len(sessions)), np.ones(len(sessions))))
    if not raw:
        raise RuntimeError("no intraday data could be loaded: " + "; ".join(problems)[:500])
    return IntradayData(sessions, raw, factors, continuous=calendar != cal.NYSE)


def price_factors(daily: pd.DataFrame, sessions: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    """Per session: what a raw price is multiplied by (dividends and splits after it) and what raw
    volume is divided by (splits), from the stored daily closes. 1 on the last day; the nearest
    known value where a day is missing."""
    out = []
    for col in ("index", "split"):
        f = (daily[col] / daily["close"]).replace([np.inf, -np.inf], np.nan).dropna()
        f = f[f > 0]
        if not len(f):
            out.append(np.ones(len(sessions)))
            continue
        f = f.reindex(f.index.union(sessions)).ffill().bfill().reindex(sessions).to_numpy(float)
        out.append(f / f[-1])
    return out[0], out[1]


# --------------------------------------------------------------------------- #
# decision schedule
# --------------------------------------------------------------------------- #
def parse_time(text: str) -> int | None:
    """Minutes after midnight for "HH:MM", or None if malformed."""
    try:
        hh, mm = text.split(":")
        h, m = int(hh), int(mm)
    except (ValueError, AttributeError):
        return None
    return h * 60 + m if 0 <= h < 24 and 0 <= m < 60 and len(mm) == 2 else None


def close_minus(text: str) -> int | None:
    """N for "close-N" (N minutes before the session's close), else None."""
    if isinstance(text, str) and text.startswith("close-") and text[6:].isdigit():
        return int(text[6:])
    return None


def decision_offsets(times: list[str], open_ts: pd.Timestamp, n: int) -> list[int]:
    """Minute offsets (1..n) of a session's decisions; n is the "close" decision.

    "HH:MM" is a clock time (skipped on days that close earlier), "close" the
    session's close and "close-N" N minutes before it (so it also fires on early-close days).
    A session that starts the evening before (forex) maps a clock time to its one
    occurrence after the open (minutes counted modulo a day).
    """
    o = open_ts.hour * 60 + open_ts.minute
    out = set()
    for t in times:
        if t == "close":
            out.add(n)
            continue
        before = close_minus(t)
        if before is not None:
            if 1 <= n - before <= n:
                out.add(n - before)
            continue
        mins = parse_time(t)
        if mins is not None and 1 <= (mins - o) % 1440 <= n:
            out.add((mins - o) % 1440)
    return sorted(out)


# --------------------------------------------------------------------------- #
# simulation
# --------------------------------------------------------------------------- #
@dataclass
class SimState:
    """Positions after a simulation: holdings and, per column, entry time and price (NaT / NaN if flat)."""

    h: np.ndarray
    entry_time: np.ndarray
    entry_px: np.ndarray


@dataclass
class IntradayRun:
    """Output of :func:`simulate`: daily SimPath, final state, last simulated row, decision times and,
    with ``keep_from``, the state config.RESUME_SESSIONS sessions before the end as (row, state)."""

    path: object
    state: SimState
    last_row: int
    decisions: list[pd.Timestamp]
    kept: tuple[int, SimState] | None = None


def _window(bars: pd.DataFrame, t: pd.Timestamp, lookback: int) -> pd.DataFrame:
    pos = int(bars.index.searchsorted(t, side="right"))
    return bars.iloc[max(0, pos - lookback): pos].copy()


def simulate(market, columns: list[str], start: int, h0, flat_bps: float | None = None, strategy=None,
             decide_from: int | None = None, entry0: SimState | None = None, until: int | None = None,
             keep_from: int | None = None) -> IntradayRun:
    """The intraday event loop (module docstring), shared by the backtest and the live ledger.

    ``start`` is a row of market.prices (a session) whose close holds ``h0``
    (weights in ``columns`` order). Sessions start+1 .. the last session with
    data for every column (or ``until``) are simulated. The strategy decides
    from the close of session ``decide_from`` (default ``start``: only its
    "close" decision) onward. ``entry0`` gives the entry time/price of the
    ``h0`` positions (default: opened at the close of ``start``). ``keep_from``: as in
    engine/backtest.py: simulate.
    """
    from engine import backtest as bt   # late import: backtest imports this module lazily too

    data = market.intraday
    if data is None:
        raise bt.StrategyError("no intraday data loaded (set the Alpaca keys, see README)")
    missing = [t for t in columns if t not in data.raw]
    if missing:
        raise bt.StrategyError(f"no intraday data for {missing}")
    index = market.prices.index
    sess_pos = data.sessions.index.get_indexer(index)
    if sess_pos[start] < 0:
        raise bt.StrategyError(f"intraday data starts {data.sessions.index[0]:%Y-%m-%d}; "
                               f"the simulation needs {index[start]:%Y-%m-%d}")
    last_sess = data.last_session(columns)
    last_row = int(index.searchsorted(data.sessions.index[last_sess], side="right")) - 1 if last_sess >= 0 else -1
    last_row = min(len(index) - 1 if until is None else until, last_row)
    decide_from = start if decide_from is None else max(start, decide_from)

    m = len(columns)
    col_pos = {t: k for k, t in enumerate(columns)}
    universe = list(strategy.universe) if strategy is not None else []
    uni_pos = [col_pos[t] for t in universe]
    g, first = data.price_grid(columns)
    opens = data.sessions["open"]
    n_min = data.sessions["minutes"].to_numpy(int)
    bars = data.bars(universe, strategy.bar, list(strategy.fields)) if strategy is not None else None
    lag = int(config.INTRADAY_EXEC_LAG_MIN)
    cost = costs.of(market, columns, flat_bps)

    h = np.asarray(h0, dtype=float).copy()
    if entry0 is None:
        close_t = np.datetime64(data.sessions["close"].iloc[sess_pos[start]], "ns")
        entry_time = np.where(h != 0, close_t, np.datetime64("NaT", "ns"))
        entry_px = np.where(h != 0, g[first[sess_pos[start]] + n_min[sess_pos[start]]], np.nan)
    else:
        entry_time, entry_px = entry0.entry_time.copy(), entry0.entry_px.copy()
    out = bt.SimPath(np.zeros(len(index)), np.zeros(len(index)), np.zeros(len(index)),
                     np.zeros((len(index), m)), list(columns))
    out.holdings[start] = h
    decisions: list[pd.Timestamp] = []
    pending_open: np.ndarray | None = None
    keep = max(keep_from, last_row - config.RESUME_SESSIONS) if keep_from is not None else -1
    kept = None

    for r in range(start, last_row + 1):
        s = int(sess_pos[r])
        if s < 0:
            raise bt.StrategyError(f"{index[r]:%Y-%m-%d}: no intraday session data")
        n = int(n_min[s])
        prices = g[first[s]: first[s] + n + 1]
        o = opens.iloc[s]
        if r < decide_from:
            offsets = []
        elif r == decide_from:
            offsets = [n] if strategy is not None and n in decision_offsets(strategy.decision_times, o, n) else []
        else:
            offsets = decision_offsets(strategy.decision_times, o, n) if strategy is not None else []
        nav, day_cost, day_trade, bust = 1.0, 0.0, 0.0, False
        pos = 0
        exec_at: dict[int, np.ndarray] = {}

        def move(a_px: np.ndarray, b_px: np.ndarray, when: str, extra: float = 0.0) -> None:
            nonlocal h, nav, bust
            held = h != 0
            with np.errstate(divide="ignore", invalid="ignore"):
                ret = b_px / a_px - 1.0
            if np.isnan(ret[held]).any():
                bad = [columns[k] for k in np.where(held & np.isnan(ret))[0]]
                raise bt.StrategyError(f"{when}: no price for held ticker(s) {bad}")
            ret = np.where(held, ret, 0.0)
            gr = float(h @ ret) + extra
            if gr <= -1.0:   # bankrupt (engine/backtest.py): the account is empty
                nav, h, bust = 0.0, np.zeros(m), True
                return
            nav *= 1.0 + gr
            h = h * (1.0 + ret) / (1.0 + gr)

        def execute(target: np.ndarray, k: int) -> None:
            nonlocal h, nav, day_cost, day_trade, entry_time, entry_px
            target = np.where(np.isnan(target), h, target)
            trade = float(np.abs(target - h).sum())
            charge = cost.trading(target - h) * nav
            nav -= charge
            day_cost += charge
            day_trade += trade
            new, old = np.sign(target), np.sign(h)
            opened = (new != 0) & (new != old)
            when = np.datetime64(o + pd.Timedelta(minutes=k), "ns")
            entry_time = np.where(new == 0, np.datetime64("NaT", "ns"), np.where(opened, when, entry_time))
            entry_px = np.where(new == 0, np.nan, np.where(opened, prices[k], entry_px))
            h = target.copy()

        if r > start:
            ps = int(sess_pos[r - 1])
            prev_close = g[first[ps] + int(n_min[ps])]
            move(prev_close, prices[0], f"{index[r]:%Y-%m-%d} open", cost.overnight(r, h))
            if pending_open is not None and not bust:
                if data.continuous:   # 24/7: a "close" order fills one minute into the next day
                    exec_at[min(lag, n)] = pending_open
                else:
                    execute(pending_open, 0)
                pending_open = None
        events = sorted(set(offsets) | {min(k + lag, n) for k in offsets if k < n} | set(exec_at) | {n})
        for k in events:
            if bust:
                break
            if r > start:
                move(prices[pos], prices[k], f"{o + pd.Timedelta(minutes=k):%Y-%m-%d %H:%M}")
                pos = k
                if bust:
                    break
                if k in exec_at:
                    execute(exec_at.pop(k), k)
            if k in offsets:
                t = o + pd.Timedelta(minutes=k)
                window = _window(bars, t, int(strategy.lookback))
                if window.isna().to_numpy().any():
                    raise bt.StrategyError(f"{t:%Y-%m-%d %H:%M}: missing intraday prices in the lookback window "
                                           "(before a ticker's first trade, or a session without trades)")
                held = [(tk, c) for tk, c in zip(universe, uni_pos) if h[c] != 0]
                ctx = dataclasses.replace(
                    bt.context_for(market, index[r], universe), time=t, is_close=(k == n),
                    holdings={tk: float(h[c]) for tk, c in held},
                    entry_date={tk: pd.Timestamp(entry_time[c]) for tk, c in held},
                    entry_price={tk: float(entry_px[c]) for tk, c in held})
                try:
                    w = strategy.weights(window, ctx)
                except Exception as exc:
                    tb = traceback.format_exception_only(type(exc), exc)[-1].strip()
                    raise bt.StrategyError(f"{t:%Y-%m-%d %H:%M}: weights() raised {tb}") from exc
                target = np.zeros(m)   # columns outside the universe are sold
                for c, x in zip(uni_pos, bt.check_weights(w, universe, t, h[uni_pos])):
                    target[c] = x
                decisions.append(t)
                if k == n:
                    pending_open = target
                else:
                    exec_at[min(k + lag, n)] = target
        if r > start:
            out.gross[r], out.cost[r], out.trade[r] = nav - 1.0 + day_cost, day_cost, day_trade
            out.holdings[r] = h
        if r == keep or (bust and kept is None and keep_from is not None):
            kept = (r, SimState(h.copy(), entry_time.copy(), entry_px.copy()))
        if bust:   # nothing left to trade with: the later rows stay zero
            break
    return IntradayRun(out, SimState(h, entry_time, entry_px), last_row, decisions, kept)


def run_backtest(strategy, market, cost_bps: float | None = None, oos_start: str = config.OOS_START):
    """Backtest an intraday strategy; returns an engine.backtest.BacktestResult (daily rows)."""
    from engine import backtest as bt

    universe = list(strategy.universe)
    index = market.prices.index
    start, note = report_start(strategy, market, oos_start)
    f = bt.first_oos_index(index, start)
    run = simulate(market, universe, f - 1, np.zeros(len(universe)), cost_bps, strategy, decide_from=f - 1, keep_from=f)
    if run.last_row < f:
        raise bt.StrategyError("no intraday data on or after OOS_START")
    sl = slice(f, run.last_row + 1)
    dates = index[sl]
    p = run.path
    gross = pd.Series(p.gross[sl], index=dates, name="gross")
    paid = pd.Series(p.cost[sl], index=dates, name="cost")
    return bt.BacktestResult(
        returns=(gross - paid).rename("ret"), gross=gross, costs=paid,
        trades=pd.Series(p.trade[sl], index=dates, name="trade"),
        holdings=pd.DataFrame(p.holdings[sl], index=dates, columns=universe),
        funding=costs.funding(market, pd.Series(p.holdings.sum(axis=1), index=index))[sl],
        decisions=run.decisions, flat_bps=cost_bps, calendar=market.calendar,
        periods_per_year=market.periods_per_year, start_note=note, state=_state(run, universe, index))


def _state(run: IntradayRun, columns: list[str], index: pd.DatetimeIndex) -> dict:
    """The kept portfolio as BacktestResult.state."""
    row, st = run.kept
    held = np.nonzero(st.h)[0]
    return {"date": index[row],
            "h": {columns[k]: float(st.h[k]) for k in held},
            "entry": {columns[k]: pd.Timestamp(st.entry_time[k]) for k in held if not np.isnat(st.entry_time[k])},
            "entry_px": {columns[k]: float(st.entry_px[k]) for k in held if not np.isnan(st.entry_px[k])}}


def extend_backtest(strategy, market, old, cost_bps: float | None = None):
    """``old`` (an intraday BacktestResult) brought up to date, as engine/backtest.py:
    extend_backtest does for daily strategies: on from the portfolio of session
    ``old.state["date"]``, deciding again at its close (whose order fills at the next open).
    ``market`` is the strategy's own market (for_universe). Returns None when it cannot;
    raises StrategyError as run_backtest.
    """
    from engine import backtest as bt

    state = old.state
    universe = list(strategy.universe)
    index = market.prices.index
    last = pd.Timestamp(state["date"])
    if last not in index or last not in old.returns.index:
        return None
    if any(t not in universe for t in state["h"]) or list(old.holdings.columns) != universe:
        return None
    s = int(index.get_loc(last))
    nat = np.datetime64("NaT", "ns")
    entries, pxs = state.get("entry") or {}, state.get("entry_px") or {}
    h0 = np.array([state["h"].get(t, 0.0) for t in universe], dtype=float)
    entry0 = SimState(h0.copy(),
                      np.array([np.datetime64(pd.Timestamp(entries[t]), "ns") if t in entries else nat
                                for t in universe], dtype="datetime64[ns]"),
                      np.array([pxs.get(t, np.nan) for t in universe], dtype=float))
    run = simulate(market, universe, s, h0, cost_bps, strategy, decide_from=s, entry0=entry0, keep_from=s)
    if run.last_row < s:
        return None
    sl = slice(s + 1, run.last_row + 1)
    dates = index[sl]
    p = run.path
    gross = pd.Series(p.gross[sl], index=dates, name="gross")
    paid = pd.Series(p.cost[sl], index=dates, name="cost")
    close = market.intraday.sessions["close"].loc[last]
    return bt.BacktestResult(
        returns=pd.concat([old.returns.loc[:last], (gross - paid).rename("ret")]),
        gross=pd.concat([old.gross.loc[:last], gross]),
        costs=pd.concat([old.costs.loc[:last], paid]),
        trades=pd.concat([old.trades.loc[:last], pd.Series(p.trade[sl], index=dates, name="trade")]),
        holdings=pd.concat([old.holdings.loc[:last], pd.DataFrame(p.holdings[sl], index=dates, columns=universe)]),
        funding=pd.concat([old.funding.loc[:last],
                           costs.funding(market, pd.Series(p.holdings.sum(axis=1), index=index))[sl]]),
        decisions=[t for t in old.decisions if t < close] + run.decisions,
        flat_bps=cost_bps, calendar=market.calendar, periods_per_year=market.periods_per_year,
        start_note=old.start_note, state=_state(run, universe, index))


def replay_entries(market, columns: list[str], history: pd.DataFrame, start: int, h0, strategy) -> SimState | None:
    """Entry times/prices of the positions held at the close of ``start`` (live ledger).

    Re-simulates the frozen code from the session before the oldest open
    position was entered (dated from ``history``, end-of-day weights) up to
    ``start``. Nothing is written; only the entries are read. A position the
    replay cannot reproduce (same side) counts as entered at the close of the
    session ``history`` first shows it.
    """
    from engine import backtest as bt

    h0 = np.asarray(h0, dtype=float)
    index = market.prices.index
    data = market.intraday
    rows = bt.entry_rows(history, columns, index) if len(history) else [-1] * len(columns)
    rows = [rw if x != 0 and rw >= 0 else (start if x != 0 else -1) for rw, x in zip(rows, h0)]
    sp = data.sessions.index.get_indexer(index[[max(rw, 0) for rw in rows]])
    g, first = data.price_grid(columns)
    n_min = data.sessions["minutes"].to_numpy(int)
    closes = data.sessions["close"].to_numpy("datetime64[ns]")
    nat = np.datetime64("NaT", "ns")
    et = np.array([closes[p] if rw >= 0 and p >= 0 else nat for rw, p in zip(rows, sp)], dtype="datetime64[ns]")
    ep = np.array([g[first[p] + n_min[p], j] if rw >= 0 and p >= 0 else np.nan
                   for j, (rw, p) in enumerate(zip(rows, sp))])
    held_rows = [rw for rw in rows if rw >= 0]
    if held_rows and min(held_rows) >= 1:
        r0 = min(held_rows) - 1
        before = history.loc[:index[r0]]
        if len(before) and before.index[-1] == index[r0]:
            hr = before.iloc[-1].reindex(columns).fillna(0.0).to_numpy(float)
            try:
                run = simulate(market, columns, r0, hr, None, strategy, decide_from=r0, until=start)
                if run.last_row == start:
                    same = (np.sign(run.state.h) == np.sign(h0)) & (h0 != 0)
                    et = np.where(same, run.state.entry_time, et)
                    ep = np.where(same, run.state.entry_px, ep)
            except bt.StrategyError:
                pass
    return SimState(h0.copy(), et, ep)


# --------------------------------------------------------------------------- #
# validation helpers (engine/validate.py)
# --------------------------------------------------------------------------- #
def report_start(cls, market, oos_start: str | pd.Timestamp = config.OOS_START) -> tuple[pd.Timestamp, str | None]:
    """First reported session of an intraday strategy, and why it is late (None when it is not): the
    first decision needs ``lookback`` bars in which every ticker is priced (backtest.report_start)."""
    from engine import backtest as bt

    data, index = market.intraday, market.prices.index
    start = index[bt.first_oos_index(index, oos_start)]
    if data is None or any(t not in data.raw for t in cls.universe) or (t0 := first_decision(cls, market, start)) is None:
        return start, None                      # coverage() says what is wrong
    bars = data.bars(list(cls.universe), cls.bar, list(cls.fields))
    firsts = {t: int(np.argmax(c.notna().to_numpy())) if c.notna().any() else len(bars) for t, c in
              (bars if list(cls.fields) == ["close"] else bars[cls.fields[0]])[list(cls.universe)].items()}
    late = max(firsts, key=lambda t: firsts[t])
    need = firsts[late] + int(cls.lookback)
    if need <= int(bars.index.searchsorted(t0, side="right")):
        return start, None
    row = int(index.searchsorted(session_of(bars.index[need - 1], market.calendar))) + 2 if need <= len(bars) else len(index)
    years = (len(index) - row) / market.periods_per_year
    since = f"{bars.index[firsts[late]]:%Y-%m-%d}" if firsts[late] < len(bars) else "no day"
    if years < config.MIN_BACKTEST_YEARS:
        raise bt.StrategyError(f"{late} has intraday prices only from {since}: with lookback {cls.lookback} {cls.bar} bars "
                               f"the backtest would be only {max(years, 0.0):.1f} years long "
                               f"(at least config.MIN_BACKTEST_YEARS = {config.MIN_BACKTEST_YEARS} needed)")
    return index[row], (f"{late} has intraday prices only from {since} and the strategy needs {cls.lookback} "
                        f"{cls.bar} bars before the first trade")


def first_decision(cls, market, start: str | pd.Timestamp = config.OOS_START) -> pd.Timestamp | None:
    """Time of the backtest's first decision (the close before ``start``, or the first time after it)."""
    from engine import backtest as bt

    data = market.intraday
    index = market.prices.index
    f = bt.first_oos_index(index, start)
    for r, only_close in ((f - 1, True), (f, False)):
        p = data.sessions.index.get_indexer([index[r]])[0]
        if p < 0:
            continue
        o, n = data.sessions["open"].iloc[p], int(data.sessions["minutes"].iloc[p])
        offs = decision_offsets(cls.decision_times, o, n)
        offs = [k for k in offs if k == n] if only_close else offs
        if offs:
            return o + pd.Timedelta(minutes=offs[0])
    return None


def coverage(cls, market) -> tuple[bool, str]:
    """data_coverage for an intraday strategy: (passed, detail)."""
    data = market.intraday
    crypto = market.calendar == cal.CRYPTO
    forex = market.calendar == cal.FOREX
    if data is None:
        return False, ("no crypto minute data could be downloaded from Coinbase" if crypto else
                       "no forex minute data could be downloaded from Dukascopy" if forex else
                       "no intraday data loaded: set APCA_API_KEY_ID / APCA_API_SECRET_KEY "
                       "(README, 'Intraday data') so it can be downloaded")
    if forex and market.carry_error:
        return False, market.carry_error
    missing = [t for t in cls.universe if t not in data.raw]
    if missing:
        where = (f"Coinbase (intraday crypto can use {', '.join(config.CRYPTO_INTRADAY_TICKERS)})"
                 if crypto else "Dukascopy" if forex else "Alpaca")
        return False, f"no intraday data could be downloaded for {missing} (check the tickers on {where})"
    from engine import backtest as bt
    try:
        start, note = report_start(cls, market)
    except bt.StrategyError as exc:
        return False, str(exc)
    t0 = first_decision(cls, market, start)
    if t0 is None:
        return False, f"intraday data does not cover the sessions around OOS_START ({config.OOS_START})"
    bars = data.bars(list(cls.universe), cls.bar, list(cls.fields))
    pos = int(bars.index.searchsorted(t0, side="right"))
    window = bars.iloc[pos - cls.lookback: pos]
    sub = window if list(cls.fields) == ["close"] else window[cls.fields[0]]
    problems = []
    for t in cls.universe:
        col = sub[t]
        if col.isna().any():
            problems.append(f"{t}: no intraday prices at {col[col.isna()].index[0]:%Y-%m-%d %H:%M}, "
                            "inside the first decision's lookback")
    _, _, starts, _ = data.grid()
    lo = int(data.sessions.index.searchsorted(session_of(t0, market.calendar)))
    end = int(data.sessions.index.searchsorted(market.prices.index[-1], side="right"))
    hi = min(data.last_session(list(cls.universe)) + 1, end)
    for t in cls.universe:
        no_trades = np.isnan(data.filled(t)["open"][starts[:-1]][lo:hi])
        if no_trades.any():
            gaps = data.sessions.index[lo:hi][no_trades]
            problems.append(f"{t}: no trades on {len(gaps)} session(s), first {gaps[0]:%Y-%m-%d}")
    if problems:
        return False, "; ".join(problems)
    last = data.sessions.index[hi - 1]
    return True, (f"intraday {cls.bar} bars for all tickers from {window.index[0]:%Y-%m-%d %H:%M} "
                  f"(warm-up start) to {last:%Y-%m-%d}" + (f"; late start {start:%Y-%m-%d}: {note}" if note else ""))


def sample_calls(cls, market, k: int) -> list[tuple[pd.Timestamp, Callable[[], pd.DataFrame], object]]:
    """About ``k`` real decision points [(time, window factory, ctx)] from the first to the last session."""
    from engine import backtest as bt

    data = market.intraday
    bars = data.bars(list(cls.universe), cls.bar, list(cls.fields))
    index = market.prices.index
    start, _ = report_start(cls, market)        # data_coverage passed
    f = bt.first_oos_index(index, start)
    p0 = data.sessions.index.searchsorted(index[f])
    p1 = min(data.last_session(list(cls.universe)), int(data.sessions.index.searchsorted(index[-1], side="right")) - 1)
    picks = sorted(set(np.linspace(p0, p1, max(1, k)).round().astype(int).tolist())) if p1 >= p0 else []
    out = []
    t0 = first_decision(cls, market, start)
    times = [t0] if t0 is not None else []
    for j, p in enumerate(picks):
        o, n = data.sessions["open"].iloc[p], int(data.sessions["minutes"].iloc[p])
        offs = decision_offsets(cls.decision_times, o, n)
        if offs:
            times.append(o + pd.Timedelta(minutes=offs[j % len(offs)]))
    for t in times:
        day = session_of(t, market.calendar)
        p = data.sessions.index.get_loc(day)
        is_close = t >= data.sessions["close"].iloc[p]
        ctx = dataclasses.replace(bt.context_for(market, day, list(cls.universe)), time=t, is_close=bool(is_close))
        out.append((t, (lambda t=t: _window(bars, t, int(cls.lookback))), ctx))
    return out


def session_of(t: pd.Timestamp, calendar: str = cal.NYSE) -> pd.Timestamp:
    """Session date of a decision time (a crypto "close" at 24:00 is 00:00 of the next calendar day).

    Forex sessions end at 17:00 New York time, so a time after 17:00 belongs to the
    next day's session.
    """
    d = pd.Timestamp(t) - pd.Timedelta(minutes=1)
    if calendar == cal.FOREX and d.hour >= 17:
        return d.normalize() + pd.Timedelta(days=1)
    return d.normalize()
