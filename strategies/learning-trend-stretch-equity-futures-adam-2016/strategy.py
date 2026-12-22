"""Learning-based trend plus long-horizon stretch rule on equity index futures.

Paper: Adam, K., Marcet, A. and Nicolini, J. P. (2016), "Stock Market
Volatility and Learning", The Journal of Finance. doi:10.1111/jofi.12364
(A theoretical model; the trading rule below is our own construction.)

Rules (meta.json "rules"):
1. Decide on the last session of each month. For each of ES=F, NQ=F, RTY=F and
   YM=F, compute simple returns from the back-adjusted front-contract price
   series.
2. 12-month trend: r12 = price_t / price_(t-252 sessions) - 1.
3. Long-horizon stretch: r_long = price_t / price_(t-630 sessions) - 1. 630
   sessions is about 30 months and stands in for 3 years because the engine
   only provides about 700 sessions of history.
4. Per-market position: if r_long > +60%, the position is flat (0). Otherwise,
   if r_long < -20%, the position is long. Otherwise, the position is long if
   r12 > 0 and flat if r12 <= 0.
5. Each market's weight is 0.25 when long and 0 when flat. Gross exposure is
   therefore at most 1.0, and the rest of NAV stays uninvested.
6. No short positions are taken.
7. A market with fewer than 631 sessions of history is flat.

Implementation notes
* "t - N sessions" is the row N positions before the decision date's row, so
  price_(t-252) is iloc[-253] and price_(t-630) is iloc[-631]. Only ratios of
  the back-adjusted series are used, never price levels.
* A market whose window holds fewer than 631 rows, or whose needed prices are
  missing or non-positive, is flat.
* lookback = 640 sessions (more than the 631 rows needed).
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TREND_LAG = 252
LONG_LAG = 630
UPPER_STRETCH = 0.60
LOWER_STRETCH = -0.20
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "M"
    lookback = 640

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = SLICE if self._is_long(prices, t) else 0.0
        return out

    @staticmethod
    def _is_long(prices: pd.DataFrame, ticker: str) -> bool:
        if ticker not in prices.columns:
            return False
        s = prices[ticker]
        if len(s) < LONG_LAG + 1:
            return False
        p_now = float(s.iloc[-1])
        p_12 = float(s.iloc[-(TREND_LAG + 1)])
        p_long = float(s.iloc[-(LONG_LAG + 1)])
        for p in (p_now, p_12, p_long):
            if not math.isfinite(p) or p <= 0.0:
                return False
        r12 = p_now / p_12 - 1.0
        r_long = p_now / p_long - 1.0
        if r_long > UPPER_STRETCH:
            return False
        if r_long < LOWER_STRETCH:
            return True
        return r12 > 0.0
