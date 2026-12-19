"""Summer low-volatility country ETF rotation.

Paper: Fiore, C. and Saha, A. (2015), "A Tale of Two Anomalies: Higher Returns
of Low-Risk Stocks and Return Seasonality", Financial Review.
doi:10.1111/fire.12066

Rules (meta.json "rules"):
1. Universe: the 17 country ETFs listed. At each month-end, compute each ETF's
   annualised standard deviation of daily returns over the last 252 sessions
   (minimum 200 valid observations; drop ETFs without enough history).
2. Rank ETFs by this volatility. Let N = number of eligible ETFs and
   k = round(N/3), at least 3.
3. Decision at the last session of April through September, applied to the
   following months of May-October (summer): hold the k lowest-volatility ETFs
   in equal weight, total weight 1.0.
4. Decision at the last session of October through March, applied to the
   following months of November-April (winter): hold the k highest-volatility
   ETFs in equal weight, total weight 1.0.
5. Long only, always fully invested, no leverage, no cash. Rebalance monthly to
   equal weights.

Implementation notes
* The season is read from the decision date's calendar month: April-September
  selects the low-volatility group, October-March the high-volatility group.
  The engine's one forced initial decision (late December, not a month-end)
  falls in the winter branch, which matches rules 3 and 4.
* Volatility is the sample standard deviation (ddof=1) of the last 252 daily
  returns, times sqrt(252). Returns are not computed across missing prices.
  An ETF with fewer than 200 valid returns in that window is left out.
* k = round(N/3) with halves rounded up (N/3 is never exactly x.5 for integer
  N, so this equals ordinary rounding). k is at least 3 and at most N. If no ETF
  is eligible, nothing is held. That should not occur with this universe.
* Ties in volatility are broken by ticker name, so the result is deterministic.
* lookback = 260 sessions. This covers the 253 prices needed for 252 returns.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 252
MIN_OBS = 200
MIN_K = 3
SUMMER_DECISION_MONTHS = {4, 5, 6, 7, 8, 9}


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWU", "EWG", "EWC", "EWA", "EWQ", "EWP", "EWI", "EWH",
        "EWS", "EWY", "EWT", "EWZ", "EWW", "EEM", "EZA", "INDA",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = (prices / prices.shift(1) - 1.0).iloc[-VOL_WINDOW:]
        counts = returns.count()
        vol = returns.std(ddof=1) * math.sqrt(252.0)

        eligible = [
            (float(vol[t]), t)
            for t in self.universe
            if t in vol.index and counts[t] >= MIN_OBS and math.isfinite(float(vol[t]))
        ]
        n = len(eligible)
        if n == 0:
            return {}
        k = min(max(int(math.floor(n / 3.0 + 0.5)), MIN_K), n)

        if ctx.date.month in SUMMER_DECISION_MONTHS:
            ranked = sorted(eligible, key=lambda x: (x[0], x[1]))
        else:
            ranked = sorted(eligible, key=lambda x: (-x[0], x[1]))

        chosen = [t for _, t in ranked[:k]]
        w = 1.0 / k
        return {t: (w if t in chosen else 0.0) for t in self.universe}
