"""Momentum with Long-Term Reversal Composite (Disagreement Dynamics).

Paper: Daniel, K., Klos, A. and Rottke, S. (2022), "The Dynamics of
Disagreement", Review of Financial Studies. doi:10.1093/rfs/hhac075

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using the adjusted closes
   provided. Rebalance on the last session of each month.
2. For each stock with at least 500 sessions of history, compute
   MOM = close[t-21]/close[t-252]-1, the 12-1 month return skipping the latest
   month.
3. Compute LTR = close[t-252]/close[t-500]-1, the return over the earlier
   window from about 24 to 12 months ago.
4. Cross-sectionally convert MOM and LTR to z-scores.
   Score = z(MOM) - 0.5*z(LTR).
5. Rank by score. Go long the top decile with equal weights summing to +1.0
   and short the bottom decile with equal weights summing to -1.0. Gross
   exposure is 2.0. Hold until the next month-end rebalance.
6. Stocks with missing data are excluded for that date.

Implementation notes
* Offsets are positional on the price window, whose last row is t:
  close[t-k] = prices.iloc[-1-k]. close[t-500] needs 501 rows, so
  lookback = 501. With fewer rows the strategy holds nothing.
* "At least 500 sessions of history" and "missing data" are read as: the stock
  must have finite, positive closes at t, t-21, t-252 and t-500; others are
  skipped for that date.
* z-scores use the cross-sectional mean and population standard deviation
  (ddof=0) of the eligible stocks; a zero standard deviation gives z = 0.
* Decile size = max(1, floor(n/10)) for n eligible stocks. Ties in score are
  broken by ticker (alphabetical) so the result is deterministic.
* The engine's forced first decision is not a month-end; it is treated like
  any other decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21          # t-21
MOM_START = 252    # t-252
LTR_START = 500    # t-500
LTR_WEIGHT = 0.5
DECILE = 10
LONG_TOTAL = 1.0
SHORT_TOTAL = -1.0


def _zscore(x: pd.Series) -> pd.Series:
    std = float(x.std(ddof=0))
    if not np.isfinite(std) or std <= 0.0:
        return pd.Series(0.0, index=x.index)
    return (x - float(x.mean())) / std


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = LTR_START + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LTR_START + 1:
            return {}

        p_t = prices.iloc[-1]
        p_skip = prices.iloc[-1 - SKIP]
        p_mom = prices.iloc[-1 - MOM_START]
        p_ltr = prices.iloc[-1 - LTR_START]

        snap = pd.DataFrame({"t": p_t, "skip": p_skip, "mom": p_mom, "ltr": p_ltr})
        snap = snap.replace([np.inf, -np.inf], np.nan).dropna()
        snap = snap[(snap > 0.0).all(axis=1)]
        n = len(snap)
        if n < 2:
            return {}

        mom = snap["skip"] / snap["mom"] - 1.0
        ltr = snap["mom"] / snap["ltr"] - 1.0
        score = _zscore(mom) - LTR_WEIGHT * _zscore(ltr)

        k = max(1, n // DECILE)
        ranked = pd.DataFrame({"score": score, "ticker": score.index.astype(str)})
        ranked = ranked.sort_values(["score", "ticker"], ascending=[False, True])
        longs = list(ranked.index[:k])
        ranked_low = ranked.sort_values(["score", "ticker"], ascending=[True, True])
        shorts = [t for t in ranked_low.index[:k] if t not in longs]
        if not shorts:
            return {}

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = LONG_TOTAL / len(longs)
        for t in shorts:
            out[str(t)] = SHORT_TOTAL / len(shorts)
        return out
