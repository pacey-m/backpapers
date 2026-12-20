"""Low-volatility 20-stock S&P 500 sleeve (price-only proxy).

Paper: Helm, C. (2026), "Three Pre-Registered Bets: A One-Shot Out-of-Sample
Test of Retail Strategy Candidates", Figshare. doi:10.6084/m9.figshare.34781529

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time).
2. At each month-end session, compute for every member the standard deviation
   of daily simple returns over the last 252 sessions. Require at least 240
   valid returns in the window; otherwise exclude the stock.
3. Rank by volatility ascending and select the 20 stocks with the lowest
   volatility.
4. Set a weight of 5% (1/20) on each selected stock, long-only; the sum of
   weights is 100% and there is no short leg or hedge.
5. Fewer than 20 eligible stocks: hold equal weights of 1/20 on those available
   and leave the rest in cash.
6. Hold until the next month-end, then recompute and rebalance fully. The
   sleeve is almost always fully invested in equities.

Implementation notes
* The return window is the last 253 closes (252 daily returns). A return is
  valid only when both closes are priced; NaN returns (recent listings, gaps)
  are not filled. Infinite returns (a zero price) count as invalid.
* Volatility is the sample standard deviation (ddof=1) of the valid returns.
* Ties in volatility are broken by column order (stable sort).
* The engine's forced first decision is not a month-end; the same rule applies
  there using the latest close.
* Execution happens at the next session's close (engine).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 252
MIN_VALID = 240
N_HOLD = 20
WEIGHT = 1.0 / N_HOLD


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(VOL_WINDOW + 1):]
        rets = window / window.shift(1) - 1.0
        rets = rets.iloc[1:].replace([np.inf, -np.inf], np.nan)

        valid = rets.count()
        vol = rets.std(ddof=1)
        eligible = vol[(valid >= MIN_VALID) & vol.notna() & np.isfinite(vol)]
        if eligible.empty:
            return {}

        chosen = eligible.sort_values(ascending=True, kind="mergesort").iloc[:N_HOLD]
        return {str(t): WEIGHT for t in chosen.index}
