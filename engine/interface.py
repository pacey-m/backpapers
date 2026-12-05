"""The strategy contract.

Every strategy, whether hand-written or AI-generated, is a file
``strategies/<id>/strategy.py`` that defines exactly one class named
``Strategy`` subclassing :class:`BaseStrategy`.

How the engine calls a daily strategy (rebalance "D", "W" or "M")
-----------------------------------------------------------------
* On every *decision date* t (chosen by ``rebalance``), the engine calls
  ``weights(prices, ctx)``.
* ``prices`` holds adjusted daily closes for ``universe`` only: one column per
  ticker and one row per NYSE session, ending **at and including** t. It holds
  at most ``lookback`` rows, so later rows are never passed in. The engine
  itself holds the full history, which is why engine/validate.py forbids the
  introspection (frames, generators, tracebacks, pd.eval/query, file reads)
  that could reach it.
* The return value is the target portfolio as ``{ticker: weight}``. Weights are
  fractions of NAV: 0.25 means 25%, and negative means short. Tickers left out
  get weight 0. Whatever is not invested (1 - sum of weights) sits in cash, which
  earns nothing. Negative cash (leverage) pays the borrow rate (config.BORROW_SPREAD_BPS).
* "No change" (for entry/exit strategies): return ``None`` to keep every
  position as it is, or give a ticker the value ``None`` to keep just that one
  (``{"SPY": None, "TLT": 0.0}`` keeps SPY and closes TLT). A kept position is
  not traded and pays no cost; it keeps drifting with its price.
* The trade executes at the close of session t + EXEC_LAG (see engine/config.py).
  Between decision dates the holdings drift with prices; the engine does not
  re-normalise them.
* ``ctx.holdings``, ``ctx.entry_date`` and ``ctx.entry_price`` describe the
  positions held at the close of t, so rules like "exit 10 sessions after
  entry" or "stop out 5% below the entry price" need no bookkeeping of their own.

Intraday strategies (rebalance "I"; US stocks and ETFs, regular hours)
----------------------------------------------------------------------
* ``decision_times`` lists when ``weights`` is called on every session:
  ``"HH:MM"`` (US Eastern clock time; skipped on days that close earlier),
  ``"close"`` (the session's close, 16:00 or the early close) or ``"close-N"``
  (N minutes before the close, so ``"close-1"`` trades at the close every day,
  early closes included).
* ``prices`` holds bars of size ``bar`` ("1Min", "5Min", "15Min", "30Min",
  "60Min" or "1Day"), indexed by the bar's END time: the last ``lookback``
  bars completed by the decision time (a bar still in progress is left out,
  so at 15:59 the last 30-minute bar is the one ending 15:30). Bars
  never span two sessions (the last bar of a day ends at the close) and cover
  regular trading hours only. With ``fields = ["close"]`` (the default) it has
  one column per ticker; with more fields (from open, high, low, close,
  volume) the columns are ``(field, ticker)``, e.g. ``prices["high"]["SPY"]``.
  Prices are adjusted for splits and dividends; volume is adjusted for splits.
* A decision at time t trades at the price of the minute ending at
  t + INTRADAY_EXEC_LAG_MIN (one minute later), so "15:59" trades at the
  close. A decision at ``"close"`` trades at the next session's opening price.
* ``ctx.time`` is the decision time; ``ctx.entry_date`` holds the time each
  position was opened and ``ctx.entry_price`` the price it was opened at.
  ``ctx.sessions_held`` counts bars of ``prices`` since entry.
* Positions held at the close are carried overnight (no forced exit); return
  ``{}`` at a late decision time to be flat overnight.

Crypto (a universe of crypto pairs such as "BTC-USD", "ETH-USD")
------------------------------------------------------------------
* Crypto trades every day, so a crypto strategy runs on the 24/7 calendar:
  every UTC calendar day is a session that closes at 24:00 UTC, weekends
  included. ``prices`` has one row per day, ``lookback`` counts days, and the
  ``ctx`` flags follow calendar days (``is_week_end`` = Sunday, ``is_month_end``
  = the last day of the month). Annualise with 365 days, not 252.
* A universe is either all crypto pairs or none: no mixing with stocks or ETFs.
* Daily closes come from Yahoo (BTC-USD and LTC-USD from 2014; most large coins
  only from 2017-11-09, which allows a lookback of up to ~50 days before 2018).
  A longer lookback or a younger coin starts the backtest later (see "Late
  start" below).
* Intraday crypto (rebalance "I"): Coinbase 1-minute bars for BTC-USD, ETH-USD
  and LTC-USD only; ``decision_times`` are UTC clock times "HH:MM" from 00:01
  to 23:59, "close" (24:00 UTC) or "close-N". The market never closes, so a
  "close" decision fills one minute into the next day, like any other decision.
* Trading costs 25 bps per unit traded by default, and both leverage and short
  positions pay a borrow rate of 10% a year (crypto borrowing is expensive).

Late start (daily strategies)
-----------------------------
* If an instrument started trading after the data begins (config.DATA_START)
  and too late to fill ``lookback`` before OOS_START, the backtest starts on
  the first session whose initial decision has ``lookback`` priced sessions
  for every instrument (engine/backtest.py: report_start). It must leave at
  least config.MIN_BACKTEST_YEARS of backtest, or the strategy fails
  data_coverage. ``weights`` never sees a missing price either way.

Rules (checked by engine/validate.py)
-------------------------------------
* Import only ``__future__``, ``dataclasses``, ``engine.interface``, ``math``,
  ``numpy``, ``pandas`` and ``typing`` (validate.ALLOWED_IMPORTS). No I/O,
  network, randomness, introspection or global state.
* Sum of absolute weights at most config.MAX_GROSS_LEVERAGE. No NaN or inf.
* Same input gives the same output, because strategies must be deterministic.
* Return a weight for tickers in ``universe`` only.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar, Literal, Mapping

import pandas as pd

Rebalance = Literal["D", "W", "M", "I"]


@dataclass(frozen=True)
class Context:
    """Facts about the decision date t, all knowable at the time of the decision.

    Calendar: the NYSE schedule is published in advance (and the crypto calendar
    is every day), so knowing how many sessions are left in the month is not
    look-ahead.

    Positions: what the strategy holds at the decision (the close of t for a
    daily strategy), after any trade that executed by then (an order still
    waiting to execute is not included). Only universe tickers with a non-zero
    weight appear. A position's entry is the session (intraday: the minute)
    that opened it; adding to it or trimming it keeps the entry, while closing
    it or flipping between long and short starts a new one. ``entry_price`` is
    the adjusted price it was opened at, on the same basis as ``prices``, so
    ``prices[t].iloc[-1] / ctx.entry_price[t] - 1`` is the position's price
    change since entry.
    """

    date: pd.Timestamp           # decision date t (a NYSE session; for crypto, a UTC day)
    session_of_month: int        # 1 = first session of t's month
    sessions_left_in_month: int  # sessions after t in the same month; 0 = t is the last
    is_month_end: bool           # t is the last session of its month
    is_week_end: bool            # t is the last session of its week (crypto: Sunday)
    holdings: Mapping[str, float] = field(default_factory=dict)            # {ticker: weight of NAV}
    entry_date: Mapping[str, pd.Timestamp] = field(default_factory=dict)   # {ticker: when it was opened}
    entry_price: Mapping[str, float] = field(default_factory=dict)         # {ticker: adjusted price then}
    time: pd.Timestamp | None = None   # intraday strategies: the decision time (US Eastern; crypto UTC); else None
    is_close: bool = True              # intraday: True at the "close" decision; daily: always True

    def sessions_held(self, ticker: str, prices: pd.DataFrame) -> int:
        """Rows of ``prices`` since ``ticker`` was entered (0 on entry; 0 if not held).

        Daily strategies: sessions. Intraday strategies: bars. ``prices`` is the
        window passed to ``weights``, so positions older than the window count
        as ``len(prices)``.
        """
        entered = self.entry_date.get(ticker)
        if entered is None:
            return 0
        return int((prices.index > entered).sum())


class BaseStrategy:
    """Subclass this as ``class Strategy(BaseStrategy)`` in strategy.py."""

    #: Tickers the strategy may trade, matching meta.json "instruments" exactly.
    universe: ClassVar[list[str]] = []
    #: "D" = call every session, "W" = last session of each week,
    #: "M" = last session of each month, "I" = intraday at ``decision_times``.
    rebalance: ClassVar[Rebalance] = "M"
    #: Rows of history passed to ``weights``: sessions (daily) or bars (intraday).
    #: The engine downloads enough warm-up data before OOS_START to fill it
    #: (an instrument that started trading later delays the start; see "Late start").
    lookback: ClassVar[int] = 260
    #: Intraday only: decision times ("HH:MM" US Eastern, or "close"), bar size and fields.
    decision_times: ClassVar[list[str]] = []
    bar: ClassVar[str] = "1Min"
    fields: ClassVar[list[str]] = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        raise NotImplementedError
