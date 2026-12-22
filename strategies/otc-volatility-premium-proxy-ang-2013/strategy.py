"""Volatility premium proxy from the OTC cross-section (S&P 500 long-short).

Paper: Ang, A., Shtauber, A. A. and Tetlock, P. C. (2013), "Asset Pricing in the
Dark: The Cross-Section of OTC Stocks", Review of Financial Studies.
doi:10.1093/rfs/hht053

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, taken from the point-in-time
   index data.
2. At each month-end, compute each stock's volatility as the standard deviation
   of daily simple returns over the last 252 sessions. Require at least 200
   valid returns.
3. Rank stocks by this volatility. Long the lowest 20% and short the highest 20%.
4. Weights are equal within each leg: +0.5 total on the long leg and -0.5 total
   on the short leg, so gross exposure is 1 and net exposure is 0.
5. Hold until the next month-end rebalance. Stocks with insufficient history are
   excluded.

Implementation notes
* lookback = 253 rows gives the last 252 daily simple returns. Returns are
  computed as p_t / p_{t-1} - 1 with no forward filling, so a NaN price gives a
  NaN return; infinite returns (zero prior price) are treated as missing.
* Volatility is the sample standard deviation (ddof=1) of the valid returns;
  stocks with fewer than 200 valid returns are dropped.
* Each leg holds floor(20% of the valid count) names, at least 1 per leg.
  With fewer than 2 valid stocks the portfolio is flat.
* Ties in volatility are broken by ticker (alphabetical) for determinism.
* The engine's forced first decision is not a month-end; the same rule is
  applied on it with the latest window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
MIN_RETURNS = 200
QUANTILE_DIVISOR = 5  # 20% per leg
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices.astype(float)
        rets = (px / px.shift(1) - 1.0).iloc[-WINDOW:]
        rets = rets.replace([np.inf, -np.inf], np.nan)

        counts = rets.count()
        valid = counts[counts >= MIN_RETURNS].index
        vol = rets[valid].std(ddof=1).dropna()
        vol = vol[np.isfinite(vol.to_numpy())]

        n_valid = len(vol)
        if n_valid < 2:
            return {}
        n_leg = max(1, n_valid // QUANTILE_DIVISOR)

        ranked = vol.sort_index().sort_values(kind="mergesort")
        longs = list(ranked.index[:n_leg])
        shorts = list(ranked.index[-n_leg:])

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = LEG_GROSS / n_leg
        for t in shorts:
            out[str(t)] = -LEG_GROSS / n_leg
        return out
