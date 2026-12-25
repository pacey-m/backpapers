"""Stepping out of equities after a VIX shock.

Paper: Ismailov Dilshod Anvarjonovich (2025), "Integrating Volatility Shocks Into
Financial Management Methodologies: Evidence From US Equity", Journal of
International Economics Research. doi:10.54216/jier.010203

Rules (meta.json "rules"):
1. Rebalance on the last NYSE session of each month.
2. Take the ^VIX closing value on that session and on the last session of the
   previous calendar month.
3. Compute the volatility shock as the current month-end VIX minus the previous
   month-end VIX, in index points.
4. If the shock is zero or negative (VIX flat or lower), set SPY to a weight of
   1.0 for the following month.
5. If the shock is positive (VIX higher), set SPY to 0 and keep the whole
   portfolio in cash.
6. ^VIX always has a weight of 0.
7. If either month-end VIX value is missing, use the most recent available close
   at or before that date. If there is no previous month-end value at all, hold
   cash.
8. The rule is expected to be out of the market in roughly 40 to 50 percent of
   months.

Implementation notes
* ^VIX is forward-filled, then the last value of each calendar month in the
  window is taken. The last group is the decision month and the one before it is
  the previous month.
* The engine's one forced initial decision, before the backtest starts, is not a
  month-end. There the latest close stands in for the current month-end value.
* If no current VIX value exists at all, the portfolio also holds cash.
* Rule 8 describes the expected behaviour and is not enforced.
* lookback = 60 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = "SPY"
SIGNAL = "^VIX"
EQUITY_WEIGHT = 1.0
SHOCK_THRESHOLD = 0.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        vix = prices[SIGNAL].ffill()
        month_end = vix.groupby(vix.index.to_period("M")).last()
        in_cash = {EQUITY: 0.0, SIGNAL: 0.0}

        if len(month_end) < 2:
            return in_cash
        current = float(month_end.iloc[-1])
        previous = float(month_end.iloc[-2])
        if pd.isna(current) or pd.isna(previous):
            return in_cash

        shock = current - previous
        if shock <= SHOCK_THRESHOLD:
            return {EQUITY: EQUITY_WEIGHT, SIGNAL: 0.0}
        return in_cash
