"""Continuing overreaction long-short (sign-weighted proxy).

Paper: Byun, S. J., Lim, S. S. and Yun, S. H. (2016), "Continuing Overreaction
and Stock Return Predictability", Journal of Financial and Quantitative
Analysis. doi:10.1017/s0022109016000594

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (last session of each month).
2. For each stock take daily returns over the past 250 sessions and record each
   day's sign (+1, -1, or 0 if the return is 0).
3. Weight the signs linearly by recency: the most recent day has weight 250 and
   the oldest day has weight 1. Divide the weighted sum by the sum of the
   weights to get the continuing-overreaction proxy CO in [-1, 1].
4. Exclude stocks with fewer than 250 sessions of history or missing prices in
   the window.
5. Rank stocks by CO. Go long the top decile with equal weights summing to
   +0.5, and short the bottom decile with equal weights summing to -0.5
   (gross exposure 1).
6. Rebalance monthly to these targets. Trades fill at the next session's close.

Implementation notes
* 250 daily returns need 251 closes, so a stock must have 251 non-missing
  closes in the last 251 rows; any stock with a NaN (or a non-finite return)
  in that window is excluded.
* Decile size is floor(n / 10), at least 1, where n is the number of eligible
  stocks. Ties in CO are broken deterministically by ticker (alphabetical).
* The engine's forced first decision is not a month-end; the same rule is
  applied there on the latest close.
* lookback = 260 sessions comfortably holds the 251 closes needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250          # daily returns in the signal
DECILE = 10
LONG_TOTAL = 0.5
SHORT_TOTAL = -0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        window = window.loc[:, window.notna().all(axis=0)]
        if window.shape[1] < 2:
            return {}

        rets = window.pct_change(fill_method=None).iloc[1:]
        finite = np.isfinite(rets.to_numpy()).all(axis=0)
        rets = rets.loc[:, finite]
        if rets.shape[1] < 2:
            return {}

        signs = np.sign(rets.to_numpy())                 # rows oldest -> newest
        w = np.arange(1, WINDOW + 1, dtype=float)        # newest day weight 250
        co = pd.Series(w @ signs / w.sum(), index=rets.columns)

        n = len(co)
        k = max(1, n // DECILE)
        frame = pd.DataFrame({"co": co.to_numpy(), "ticker": co.index.astype(str)},
                             index=co.index)
        longs = frame.sort_values(["co", "ticker"], ascending=[False, True]).index[:k]
        shorts = frame.sort_values(["co", "ticker"], ascending=[True, True]).index[:k]

        out: dict[str, float] = {}
        for t in shorts:
            out[str(t)] = SHORT_TOTAL / k
        for t in longs:
            out[str(t)] = LONG_TOTAL / k
        return out
