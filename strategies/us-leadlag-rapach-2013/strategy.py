"""US lead-lag in international stock markets.

Paper: Rapach, D. E., Strauss, J. K. and Zhou, G. (2013), "International Stock
Return Predictability: What Is the Role of the United States?", The Journal of
Finance 68(4), 1633-1662. doi:10.1111/jofi.12041

Rules (meta.json "rules"):
1. Decide on the last session of each month.
2. Signal: the US monthly return is SPY's adjusted close on the decision date
   divided by SPY's adjusted close on the last session of the previous month,
   minus 1.
3. If the US monthly return is above zero, hold each of the ten country ETFs
   (EWA, EWC, EWQ, EWG, EWI, EWJ, EWN, EWD, EWL, EWU) long at +10% of NAV
   (100% long in total).
4. If the US monthly return is below zero, hold each of the ten country ETFs
   short at -10% of NAV (100% short in total).
5. If the US monthly return is exactly zero, or SPY's previous month-end close is
   unavailable, hold no positions.
6. SPY's weight is always 0. Positions are kept until the next month-end
   decision.
7. Based on how often US stocks fall in a month, the basket is expected to be
   short roughly a third of the time.

Implementation notes
* Rule 7 describes an expected outcome, not a trading condition.
* The previous month-end close is the last available SPY close in the calendar
  month before the decision date's month.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end. There the same formula is applied to the latest close (a
  month-to-date return).
* A country ETF with no price on the decision date gets weight 0; the others stay
  at 10% each (no rescaling).
* If SPY has no price on the decision date, hold no positions.
* lookback = 45 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
COUNTRIES = ["EWA", "EWC", "EWQ", "EWG", "EWI", "EWJ", "EWN", "EWD", "EWL", "EWU"]
SLICE = 0.10


class Strategy(BaseStrategy):
    universe = ["EWA", "EWC", "EWQ", "EWG", "EWI", "EWJ", "EWN", "EWD", "EWL", "EWU", "SPY"]
    rebalance = "M"
    lookback = 45

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        spy = prices[SIGNAL].dropna()
        month_end = spy.groupby(spy.index.to_period("M")).last()
        previous_month = ctx.date.to_period("M") - 1
        close = prices[SIGNAL].iloc[-1]
        if pd.isna(close) or previous_month not in month_end.index:
            return flat

        us_return = float(close / month_end[previous_month] - 1.0)
        if us_return > 0.0:
            weight = SLICE
        elif us_return < 0.0:
            weight = -SLICE
        else:
            return flat

        latest = prices.iloc[-1]
        target = {t: (weight if pd.notna(latest[t]) else 0.0) for t in COUNTRIES}
        target[SIGNAL] = 0.0
        return target
