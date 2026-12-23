"""Quarterly earnings-cycle seasonality long-short (S&P 500).

Paper: Johnson, T. L., Kim, J. and So, E. C. (2019), "Expectations Management
and Stock Returns", Review of Financial Studies. doi:10.1093/rfs/hhz141

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using the point-in-time
   adjusted daily closes provided.
2. Rebalance on the last session of each month. Call this month-end t.
3. For each stock, take its month-end closes and compute monthly returns. Only
   stocks with all required closes available are eligible.
4. Signal: the average of the stock's monthly returns for the months ending at
   month-end t-2, t-5, t-8, t-11, t-14 and t-17. These are the months at the
   same phase of the quarterly cycle as the coming month t+1 (lags of 3, 6,
   ..., 18 months). Each monthly return is
   close(end of month m)/close(end of month m-1) - 1. This needs month-end
   closes back to t-18.
5. Rank eligible stocks on the signal. Go long the top 10% in equal weight,
   totalling +1.0 of NAV. Go short the bottom 10% in equal weight, totalling
   -1.0 of NAV. Gross exposure is 2.0.
6. Hold until the next month-end, then recompute. If fewer than 50 stocks are
   eligible, hold no positions.

Implementation notes
* Month-end closes are the closes on the last session of each calendar month in
  the window (the actual last row of the month, so a stock without a price on
  that session gets NaN rather than a stale earlier close). The decision date's
  row is month-end t; the engine's forced first decision (not a month-end) uses
  its latest close as t.
* Required closes are month-ends t-18 ... t-2 (17 closes, 16 monthly returns of
  which six are used). A stock with any NaN or non-positive close among those
  six return pairs is ineligible.
* The 10% cut-off is floor(n * 0.1) names per side, at least 1. Ties are broken
  deterministically by ticker.
* lookback = 500 sessions (the index universe's maximum, about 24 months),
  which always contains the 19 month-ends t-18 ... t.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LAGS = [2, 5, 8, 11, 14, 17]   # month-ends t-k whose monthly returns are averaged
MONTHS_NEEDED = 19             # month-ends t-18 ... t
DECILE = 0.10
MIN_ELIGIBLE = 50
SIDE_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("M")
        is_last = np.append(periods[1:] != periods[:-1], True)
        month_end = prices.loc[is_last]
        if len(month_end) < MONTHS_NEEDED:
            return {}

        rets = []
        for k in LAGS:
            end = month_end.iloc[-1 - k]
            start = month_end.iloc[-2 - k]
            valid = end.notna() & start.notna() & (end > 0) & (start > 0)
            rets.append((end / start - 1.0).where(valid))
        panel = pd.concat(rets, axis=1)
        signal = panel.dropna(how="any").mean(axis=1)
        signal = signal[np.isfinite(signal.to_numpy())]

        n = len(signal)
        if n < MIN_ELIGIBLE:
            return {}
        k_side = max(1, math.floor(n * DECILE))

        ranked = (
            pd.DataFrame({"ticker": signal.index.astype(str), "sig": signal.to_numpy()})
            .sort_values(["sig", "ticker"], ascending=[False, True])
        )
        longs = list(ranked["ticker"].iloc[:k_side])
        shorts_df = ranked.sort_values(["sig", "ticker"], ascending=[True, True])
        shorts = list(shorts_df["ticker"].iloc[:k_side])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = SIDE_WEIGHT / k_side
        for t in shorts:
            out[t] = -SIDE_WEIGHT / k_side
        return out
