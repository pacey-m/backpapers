"""Dekansho-bushi half-year switch on E-mini S&P 500 futures.

Paper: Sakakibara, S., Yamasaki, T. and Okada, K. (2013), "The Calendar
Structure of the Japanese Stock Market: The 'Sell in May Effect' versus the
'Dekansho-bushi Effect'", International Review of Finance.
doi:10.1111/irfi.12003

Rules (meta.json "rules"):
1. Universe: the single futures market ES=F (front E-mini S&P 500). Rebalance
   on the last NYSE session of each month.
2. At each month-end decision date, find the calendar month that follows (the
   month of the next session). If that month is January to June, set the ES=F
   target weight to +1.0 (long, notional equal to 100% of NAV).
3. If the following month is July to December, set the ES=F target weight to
   -1.0 (short, 100% of NAV).
4. So the position is long from the close of the first session after the
   December month-end to the close after the June month-end, and short from
   there to the close after the November month-end. The position flips only at
   the December and June month-ends; at other month-ends the target is
   unchanged and no trade occurs.
5. No other signal, no stop, no leverage beyond 1.0 gross. The strategy is
   always invested, half the year long and half short.

Implementation notes
* "The month of the next session": at a month-end (sessions_left_in_month == 0)
  it is the next calendar month; on the engine's forced first decision, which
  is usually not a month-end, the next session is in the same month, so that
  month sets the initial position (no warm-up needed).
* Rule 4 ("no trade occurs" when the target is unchanged) is implemented by
  returning None when the current ES=F position already has the target's sign,
  so the position drifts with its price and is not rebalanced back to exactly
  +/-1.0 each month. A full +/-1.0 trade is sent only when the sign must flip
  (or no position is held).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
LONG_MONTHS = range(1, 7)  # January to June
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = ctx.date.month
        if ctx.sessions_left_in_month == 0:
            month = month % 12 + 1
        target = WEIGHT if month in LONG_MONTHS else -WEIGHT

        held = float(ctx.holdings.get(TICKER, 0.0))
        if held != 0.0 and (held > 0.0) == (target > 0.0):
            return None
        return {TICKER: float(target)}
