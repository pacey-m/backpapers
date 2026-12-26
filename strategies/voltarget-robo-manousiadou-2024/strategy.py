"""8% volatility target on a robo-advisor multi-asset portfolio.

Paper: Manousiadou, A. A. (2024), "Managing Portfolio Volatility Automatically:
Insights from Wealth Front Robo-Advisor", Journal of Investment, Banking and
Finance 2(1), 01-15. doi:10.33140/jibf.02.01.15

Rules (meta.json "rules"):
1. Base weights: VTI 42%, VTEB 35%, VEA 10%, VWO 9%, VIG 2%, SCHP 2%.
2. Decide at the close of the last session of each month.
3. Take the last 252 daily simple returns of each ETF up to and including the
   decision date (253 adjusted closes). Each day's portfolio return is the sum of
   base weight times ETF return, with the base weights held constant.
4. Portfolio volatility is the sample standard deviation of those 252 portfolio
   returns multiplied by the square root of 252.
5. Exposure is the smaller of 1 and 0.08 divided by portfolio volatility. No
   leverage is used.
6. Each ETF's target weight is its base weight times the exposure. The remainder
   stays in cash, which earns nothing.
7. The portfolio is long-only and never leaves the market completely; it holds
   partial cash only when trailing volatility exceeds 8%.
8. If fewer than 253 closes are available for any of the six ETFs, hold nothing.

Implementation notes
* Returns are computed on the six ETFs' common dates: rows with any missing price
  are dropped before the last 253 closes are taken.
* If portfolio volatility is zero or not finite, hold nothing.
* Rule 7 describes the outcome of rules 5 and 6 and needs no separate code. The
  "hold nothing" cases (rule 8 and unusable volatility) are its only exceptions.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; the same calculation is applied there.
* lookback = 260 sessions covers the 253 closes required.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

BASE_WEIGHTS = {
    "VTI": 0.42,
    "VTEB": 0.35,
    "VEA": 0.10,
    "VWO": 0.09,
    "VIG": 0.02,
    "SCHP": 0.02,
}
RETURN_DAYS = 252
TARGET_VOL = 0.08
MAX_EXPOSURE = 1.0
ANNUALISATION = 252


class Strategy(BaseStrategy):
    universe = ["VTI", "VTEB", "VEA", "VWO", "VIG", "SCHP"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe].dropna()
        if len(closes) < RETURN_DAYS + 1:
            return {}

        returns = closes.iloc[-(RETURN_DAYS + 1):].pct_change().iloc[1:]
        portfolio = returns.mul(pd.Series(BASE_WEIGHTS), axis=1).sum(axis=1)
        vol = float(portfolio.std(ddof=1)) * math.sqrt(ANNUALISATION)
        if not math.isfinite(vol) or vol <= 0.0:
            return {}

        exposure = min(MAX_EXPOSURE, TARGET_VOL / vol)
        return {t: float(BASE_WEIGHTS[t] * exposure) for t in self.universe}
