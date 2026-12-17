"""Attention-gated weekly momentum in China A-shares.

Paper: Liu, C., You, Y., Yang, Y. and Yu, C. (2026), "Investor Participation
and Time-varying Return Predictability", SSRN working paper.
doi:10.2139/ssrn.7793279

Rules (meta.json "rules"):
1. Use weekly rebalancing on the last session of each week, with weekly closes
   of ASHR.
2. Compute the weekly return r1 = close(t)/close(t-1 week) - 1.
3. Attention proxy A(t) = mean of the absolute weekly returns over the last
   4 weeks.
4. Compute the median of A over the previous 52 weeks (the 52 weekly values of
   A before the current one). The state is HIGH if A(t) is above that median.
5. If the state is HIGH and r1 > 0, set the ASHR weight to +1.0. If the state
   is HIGH and r1 < 0, set it to -1.0.
6. If the state is not HIGH, set the weight to 0 (cash, no interest).
7. Expected to be in the market about half of the time.

Implementation notes
* Weekly closes are the last close of each calendar week in the window
  (``to_period("W")``). The decision date's close is the last row, so it is the
  current weekly close. The engine's forced first decision is usually not a
  week-end; there the latest close stands in for the week's close.
* "Last 4 weeks" means the current weekly return and the three before it.
* The state needs 53 values of A (the current one plus 52 before it), i.e. 56
  weekly returns and 57 weekly closes. Until they exist the weight is 0.
  lookback = 320 sessions (about 64 weeks) covers this with room for holidays.
  A partial first week in the window still has its true week-end close.
* "Above the median" is strict (A(t) > median). If r1 is exactly 0 in the HIGH
  state, the weight is 0 (the rules give no direction).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ASHR"
ATTENTION_WEEKS = 4
MEDIAN_WEEKS = 52
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["ASHR"]
    rebalance = "W"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        weekly = close.groupby(close.index.to_period("W")).last()
        weekly_ret = weekly.pct_change().dropna()
        attention = weekly_ret.abs().rolling(ATTENTION_WEEKS).mean().dropna()
        if len(attention) < MEDIAN_WEEKS + 1:
            return {TICKER: 0.0}

        a_now = float(attention.iloc[-1])
        median_prev = float(attention.iloc[-(MEDIAN_WEEKS + 1):-1].median())
        r1 = float(weekly_ret.iloc[-1])
        if not (math.isfinite(a_now) and math.isfinite(median_prev) and math.isfinite(r1)):
            return {TICKER: 0.0}

        if a_now > median_prev:
            if r1 > 0.0:
                return {TICKER: WEIGHT}
            if r1 < 0.0:
                return {TICKER: -WEIGHT}
        return {TICKER: 0.0}
