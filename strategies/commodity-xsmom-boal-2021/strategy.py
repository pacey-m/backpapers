"""Cross-sectional momentum in commodity futures.

Paper: Boal, F. and Wiederhold, J. (2021), "Rethinking Commodities", The Journal
of Alternative Investments. doi:10.3905/jai.2021.1.132

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures CL, BZ, NG, RB, HO, GC, SI, HG, PL, PA,
   ZC, ZS, ZW, KE, ZM, ZL, LE, HE, GF, KT, YO, CJ and TT (front contract,
   back-adjusted prices).
2. Decide on the last session of each month. For each market, take its month-end
   closes, using the last available close within each calendar month.
3. The signal is the 12-month return: the current month-end close divided by the
   month-end close 12 months earlier, minus 1. No recent month is skipped.
4. A market is eligible only if it has both of those closes and a price within
   the current month. Let N be the number of eligible markets and
   K = floor(N / 3). If N is below 6, hold no positions.
5. Rank the eligible markets by the signal from highest to lowest, breaking ties
   by ticker in alphabetical order.
6. Go long the top K markets, each with weight +0.5 / K, and short the bottom K
   markets, each with weight -0.5 / K. All other markets have zero weight.
7. Total long notional is 50% of NAV and total short notional is 50% of NAV
   (gross exposure 100%). Hold until the next month-end.

Implementation notes
* Month-end closes are the last non-missing close of each calendar month, with
  no forward fill across months. The close 12 months earlier is looked up by
  calendar month, so gaps in the months between do not matter.
* The decision date's month is the current month. On the engine's forced initial
  decision, which need not be a month-end, the latest close of that month is used.
* A close must also be positive to count, so that the return is meaningful.
* lookback = 280 sessions covers the current month and the 12 before it.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
MIN_ELIGIBLE = 6
BUCKETS = 3
LEG_NOTIONAL = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        monthly = prices.groupby(prices.index.to_period("M")).last()
        current_month = ctx.date.to_period("M")
        ends = monthly.reindex([current_month - MOMENTUM_MONTHS, current_month])
        past = ends.iloc[0]
        now = ends.iloc[1]

        # Comparisons with NaN are False, so missing closes are not eligible.
        eligible = [t for t in self.universe if past[t] > 0.0 and now[t] > 0.0]
        target = {t: 0.0 for t in self.universe}
        if len(eligible) < MIN_ELIGIBLE:
            return target

        signal = {t: float(now[t] / past[t] - 1.0) for t in eligible}
        ranked = sorted(eligible, key=lambda t: (-signal[t], t))
        k = len(ranked) // BUCKETS
        for ticker in ranked[:k]:
            target[ticker] = LEG_NOTIONAL / k
        for ticker in ranked[-k:]:
            target[ticker] = -LEG_NOTIONAL / k
        return target
