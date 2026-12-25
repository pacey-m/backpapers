"""Next-day trend chasing in Bitcoin, Ether and Litecoin.

Paper: Griffin, J. M. and Harris, J. H. (2023), "Investor behavior over the rise
and fall of Nasdaq", RePEc: Research Papers in Economics.
doi:10.57912/23890632

Rules (meta.json "rules"):
1. The strategy runs on the 24/7 crypto calendar and makes one decision every
   UTC day, including weekends, at "close-1" (23:59 UTC). Orders fill one minute
   later, at the end of the UTC day.
2. For each of BTC-USD, ETH-USD and LTC-USD separately, compute the day's return
   as the latest price known at the decision time divided by that coin's closing
   price of the previous UTC day (the last price before 24:00 UTC), minus 1.
3. If the return is positive, set the coin's target weight to +1/3 of NAV (long).
4. If the return is negative, set the coin's target weight to -1/3 of NAV (short).
5. If the return is exactly zero, or either of the two prices is missing, set
   that coin's target weight to 0. The other coins keep their own 1/3 weights and
   nothing is redistributed.
6. Targets are reset at every daily decision, so each position lasts one day
   unless the next day's signal has the same sign. Gross exposure is at most 100%
   of NAV, and net exposure ranges from -100% to +100% depending on how many
   coins rose.

Implementation notes
* 1-minute bars, so that the latest price at 23:59 is the bar ending 23:59.
* Bars are indexed by their END time, so the bar ending at 24:00 carries the next
  date's 00:00. Each bar is assigned to a UTC day by the time one minute before
  its end.
* The latest price is the coin's last bar of the decision day completed by 23:59.
  A coin with no bar that day, or none on the previous calendar day, gets 0;
  earlier days are never used instead.
* lookback = 1440 bars: at most 1439 bars of the current day are complete at
  23:59, so the window always reaches the previous day's last bar.
* Full target weights for all three coins are returned at every decision.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 3.0
BAR_LENGTH = pd.Timedelta(minutes=1)
ONE_DAY = pd.Timedelta(days=1)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    lookback = 1440

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        bar_day = (prices.index - BAR_LENGTH).normalize()
        today = ctx.time.normalize()
        is_today = bar_day == today
        is_previous = bar_day == today - ONE_DAY

        targets: dict[str, float] = {}
        for coin in self.universe:
            latest = prices.loc[is_today, coin].dropna()
            previous = prices.loc[is_previous, coin].dropna()
            target = 0.0
            if len(latest) > 0 and len(previous) > 0:
                day_return = float(latest.iloc[-1]) / float(previous.iloc[-1]) - 1.0
                if day_return > 0.0:
                    target = SLICE
                elif day_return < 0.0:
                    target = -SLICE
            targets[coin] = target
        return targets
