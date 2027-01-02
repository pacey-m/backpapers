"""9-month long-short time-series momentum on S&P 500 futures.

Paper: Struck, C. C. and Cheng, E. (2019), "Time-Series Momentum: A Monte Carlo
Approach", The Journal of Financial Data Science. doi:10.3905/jfds.2019.1.012

Rules (meta.json "rules"):
1. The only instrument is the S&P 500 future (ES=F).
2. At the last session of each month, compute the cumulative return over the
   past 9 months: the ES=F adjusted close at this month-end divided by the close
   at the month-end nine months earlier, minus 1. No recent month is skipped.
3. If that return is positive, set the ES=F weight to +1.0 (long, 100%
   notional); otherwise set it to -1.0 (short, 100% notional).
4. Rebalance on the last session of each month and hold the position for one
   month, with no volatility scaling, filter or stop.

Implementation notes
* Month-end closes are the last close of each calendar month in the window, so
  the signal is close[m] / close[m-9] - 1 and needs 10 month-end closes. With
  fewer, no position is held.
* A return of exactly zero counts as short (it is not positive).
* The engine's one forced initial decision, before reporting starts, is not a
  month-end; there the latest close stands in for the current month-end close.
* The target weight is returned at every month-end, so the position is reset to
  100% notional once a month.
* The paper's printed formula (a price ratio divided by its absolute value) is
  always +1, so the written definition (sign of the cumulative return) is used.
* lookback = 230 sessions (about 11 months) always contains the 10 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
MOMENTUM_MONTHS = 9
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "M"
    lookback = 230

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER]
        month_end = close.groupby(prices.index.to_period("M")).last().dropna()
        if len(month_end) < MOMENTUM_MONTHS + 1:
            return {TICKER: 0.0}
        past_return = float(month_end.iloc[-1] / month_end.iloc[-1 - MOMENTUM_MONTHS]) - 1.0
        return {TICKER: POSITION if past_return > 0.0 else -POSITION}
