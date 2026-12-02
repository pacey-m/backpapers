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
* The trade executes at the close of session t + EXEC_LAG (see engine/config.py).
  Between decision dates the holdings drift with prices; the engine does not
  re-normalise them.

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

from dataclasses import dataclass
from typing import ClassVar, Literal

import pandas as pd

Rebalance = Literal["D", "W", "M"]


@dataclass(frozen=True)
class Context:
    """Calendar facts about the decision date, all knowable at the close of t.

    The NYSE schedule is published in advance, so knowing how many sessions are
    left in the month is not look-ahead.
    """

    date: pd.Timestamp           # decision date t (a NYSE session)
    session_of_month: int        # 1 = first NYSE session of t's month
    sessions_left_in_month: int  # sessions after t in the same month; 0 = t is the last
    is_month_end: bool           # t is the last NYSE session of its month
    is_week_end: bool            # t is the last NYSE session of its week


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

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raise NotImplementedError
