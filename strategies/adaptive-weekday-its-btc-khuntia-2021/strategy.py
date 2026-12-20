"""Adaptive weekday calendar implied trading strategy on Bitcoin.

Paper: Khuntia, S. and Pattanayak, J. K. (2021), "Adaptive calendar effects and
volume of extra returns in the cryptocurrency market", International Journal of
Emerging Markets. doi:10.1108/ijoem-06-2020-0682

Rules (meta.json "rules"):
1. Universe: BTC-USD only, daily closes on the 24/7 UTC calendar. Rebalance daily.
2. At each decision date t (close of day t), the position is filled at the close
   of day t+1 and earns the return of day t+2 (close t+1 to close t+2). The
   target weekday is therefore the weekday of day t+2.
3. Using the last 364 daily close-to-close returns up to and including day t,
   collect the returns that fell on the target weekday (about 52 observations)
   and compute their mean.
4. If that mean is greater than 0, set the BTC-USD weight to +1.0; otherwise set
   the weight to 0 (cash). Never short, no leverage.
5. No signal before 364 days of history are available; stay in cash.
6. The rule is expected to be in cash roughly 40-50% of the time.

Implementation notes
* The return "of day d" is close(d-1) to close(d), so it is assigned to the
  weekday of its end date d (UTC calendar day).
* The crypto calendar has one session per calendar day, so day t+2 is
  t + 2 calendar days. 364 returns hold exactly 52 per weekday.
* lookback = 365 rows gives the 364 returns. With fewer than 364 valid
  returns, or no observation for the target weekday, the weight is 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
WINDOW = 364
HOLD_OFFSET_DAYS = 2


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[TICKER].pct_change().iloc[-WINDOW:].dropna()
        if len(returns) < WINDOW:
            return {TICKER: 0.0}

        target_day = (prices.index[-1] + pd.Timedelta(days=HOLD_OFFSET_DAYS)).day_of_week
        same_day = returns[returns.index.day_of_week == target_day]
        if len(same_day) == 0:
            return {TICKER: 0.0}

        mean_ret = float(same_day.mean())
        return {TICKER: 1.0 if mean_ret > 0.0 else 0.0}
