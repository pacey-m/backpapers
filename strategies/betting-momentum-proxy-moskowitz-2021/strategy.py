"""Cross-sectional momentum proxy for betting-market momentum.

Paper: Moskowitz, T. J. (2021), "Asset Pricing and Sports Betting",
The Journal of Finance. doi:10.1111/jofi.13082

Rules (meta.json "rules"):
1. Universe: members of the S&P 500 on each decision date (point-in-time).
2. At each month-end, for each stock compute the total return from the close
   252 sessions earlier to the close 21 sessions earlier (12-1 month
   momentum). Skip stocks with insufficient history.
3. Rank stocks by this return. Go long the top 20% (quintile) with equal
   weights summing to +1.0, and short the bottom 20% with equal weights
   summing to -1.0.
4. Gross exposure is 2.0 and net exposure is about 0. Hold until the next
   month-end rebalance, then recompute everything.

Implementation notes
* Offsets are counted back from the decision date's close (the last row):
  "252 sessions earlier" is prices.iloc[-253] and "21 sessions earlier" is
  prices.iloc[-22]. Momentum = close[-22] / close[-253] - 1.
* Stocks with a NaN (or non-positive) price at either offset are skipped.
* Quintile size is floor(20% of the ranked stocks) on each side (our reading
  of "top 20%"). Ties are broken by ticker name so the result is deterministic.
* Each long gets +1/N_long and each short -1/N_short.
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close as the reference.
* lookback = 260 sessions covers the 253 rows needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_OFFSET = 252   # sessions back for the start of the momentum window
SKIP_OFFSET = 21    # sessions back for the end of the momentum window
QUANTILE = 0.20


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_OFFSET + 1:
            return {}
        start = prices.iloc[-(LONG_OFFSET + 1)]
        end = prices.iloc[-(SKIP_OFFSET + 1)]
        valid = start.notna() & end.notna() & (start > 0) & (end > 0)
        mom = (end[valid] / start[valid] - 1.0).astype(float)
        if mom.empty:
            return {}

        n = int(len(mom) * QUANTILE)
        if n == 0:
            return {}

        table = pd.DataFrame({"mom": mom.values, "ticker": [str(t) for t in mom.index]})
        longs = table.sort_values(["mom", "ticker"], ascending=[False, True])["ticker"].iloc[:n]
        shorts = table.sort_values(["mom", "ticker"], ascending=[True, True])["ticker"].iloc[:n]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = 1.0 / n
        for t in shorts:
            out[t] = -1.0 / n
        return out
