"""ETH/XRP medium-term lead signal trading an LTC/BCH basket.

Paper: Jiang, S., Zhou, J. and Qiu, S. (2022), "Is there any correlation between
digital currency price fluctuation? Based on the DCC-GARCH and wavelet coherence
analysis", Economic Research-Ekonomska Istrazivanja.
doi:10.1080/1331677x.2022.2134901

Rules (meta.json "rules"):
1. Weekly decision on the last session (UTC calendar day) of each week. Crypto
   trades 24/7.
2. Compute the 20-day simple return of ETH-USD and of XRP-USD from daily closes:
   close_t / close_{t-20} - 1.
3. Leader signal S = average of the two returns (equal-weight ETH/XRP pair).
4. If S > 0, set weight +0.5 in LTC-USD and +0.5 in BCH-USD (long basket).
5. If S < 0, set weight -0.5 in LTC-USD and -0.5 in BCH-USD (short basket).
6. If S == 0, hold zero weight.
7. ETH-USD and XRP-USD always have weight 0. Gross exposure is 1.0, with no cash
   rule beyond this.
8. The strategy is always invested, long or short. Expect a short position about
   40-45% of the time.

Implementation notes
* Crypto runs on the 24/7 calendar, so rebalance "W" decides on Sunday (UTC) and
  the 20-day return spans 20 calendar days (21 closes).
* If fewer than 21 rows are available, or any leader or follower close needed is
  missing, non-finite or non-positive, the strategy holds zero weight (per the
  extraction notes). The engine guarantees prices, so this should not occur.
* lookback = 30 days comfortably holds the 21 closes needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEADERS = ["ETH-USD", "XRP-USD"]
FOLLOWERS = ["LTC-USD", "BCH-USD"]
LOOKBACK_DAYS = 20
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD"]
    rebalance = "W"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < LOOKBACK_DAYS + 1:
            return flat

        last = prices.iloc[-1]
        start = prices.iloc[-(LOOKBACK_DAYS + 1)]
        for t in FOLLOWERS:
            v = float(last[t])
            if not math.isfinite(v) or v <= 0.0:
                return flat

        returns = []
        for t in LEADERS:
            p1, p0 = float(last[t]), float(start[t])
            if not (math.isfinite(p1) and math.isfinite(p0)) or p0 <= 0.0:
                return flat
            returns.append(p1 / p0 - 1.0)
        signal = sum(returns) / len(returns)

        if signal > 0.0:
            side = LEG_WEIGHT
        elif signal < 0.0:
            side = -LEG_WEIGHT
        else:
            return flat

        out = dict(flat)
        for t in FOLLOWERS:
            out[t] = side
        return out
