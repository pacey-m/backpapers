"""The strategy contract.

Every strategy, whether hand-written or AI-generated, is a file
``strategies/<id>/strategy.py`` that defines exactly one class named
``Strategy`` subclassing :class:`BaseStrategy`.

How the engine calls a strategy
-------------------------------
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

Rebalance = Literal["D", "W", "M"]


@dataclass(frozen=True)
class Context:
    """Facts about the decision date t, all knowable at the close of t.

    Calendar: the NYSE schedule is published in advance, so knowing how many
    sessions are left in the month is not look-ahead.

    Positions: what the strategy holds at the close of t, after any trade that
    executed at that close (an order still waiting to execute is not included).
    Only universe tickers with a non-zero weight appear. A position's entry is
    the session whose close opened it; adding to it or trimming it keeps the
    entry, while closing it or flipping between long and short starts a new one.
    ``entry_price`` is the adjusted close on ``entry_date``, the same price
    series as ``prices``, so ``prices[t].iloc[-1] / ctx.entry_price[t] - 1`` is
    the position's price change since entry.
    """

    date: pd.Timestamp           # decision date t (a NYSE session)
    session_of_month: int        # 1 = first NYSE session of t's month
    sessions_left_in_month: int  # sessions after t in the same month; 0 = t is the last
    is_month_end: bool           # t is the last NYSE session of its month
    is_week_end: bool            # t is the last NYSE session of its week
    holdings: Mapping[str, float] = field(default_factory=dict)            # {ticker: weight of NAV}
    entry_date: Mapping[str, pd.Timestamp] = field(default_factory=dict)   # {ticker: session it was opened}
    entry_price: Mapping[str, float] = field(default_factory=dict)         # {ticker: adjusted close then}

    def sessions_held(self, ticker: str, prices: pd.DataFrame) -> int:
        """Sessions since ``ticker`` was entered (0 on the entry session; 0 if not held).

        ``prices`` is the window passed to ``weights``, so positions older than
        the window count as ``len(prices)``.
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
    #: "M" = last session of each month.
    rebalance: ClassVar[Rebalance] = "M"
    #: Number of sessions of history passed to ``weights``. The engine
    #: downloads enough warm-up data before OOS_START to fill it.
    lookback: ClassVar[int] = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        raise NotImplementedError
