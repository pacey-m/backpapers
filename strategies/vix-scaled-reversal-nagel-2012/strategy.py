"""VIX-scaled short-term reversal (liquidity provision).

Paper: Nagel, S. (2012), "Evaporating Liquidity", Review of Financial Studies
25(7), 2005-2039. doi:10.1093/rfs/hhs066

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide on the last session
   of each week.
2. For each stock, compute the past 5-session return from adjusted closes. Drop
   stocks with missing data.
3. Compute the cross-sectional mean return m and the deviation d_i = r_i - m.
4. Raw weight w_i = -d_i / sum_j |d_j|. This gives a dollar-neutral book with
   gross exposure 1: long recent losers, short recent winners.
5. Read the ^VIX close on the decision date. Gross scale
   g = min(2.0, max(0.5, VIX/20)).
6. Final weight = g * w_i, so gross exposure is between 0.5 and 2 and the sum of
   absolute weights never exceeds 2. The ^VIX weight is always 0.
7. Trades execute at the next session close. The book is rebuilt fully each
   week; there is no cash return.

Implementation notes
* Stocks are every column of ``prices`` except "^VIX" (point-in-time members).
* "Missing data" means any NaN or non-positive close in the last 6 rows (the
  decision-date close and the 5 before it); such stocks are dropped. The mean m
  and the normaliser sum_j |d_j| use only the remaining stocks.
* If the ^VIX close is missing on the decision date, the last available ^VIX
  close in the window is used. If there is none at all, or every deviation is
  zero, the strategy holds nothing that week.
* Floating-point rounding can push gross exposure a hair above 2 when g = 2;
  in that case the book is shrunk by a negligible factor to stay within the
  engine's 2.0 limit.
* The engine's forced first decision is not a week-end; the rule is applied
  there unchanged.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
HORIZON = 5
VIX_BASE = 20.0
MIN_SCALE = 0.5
MAX_SCALE = 2.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "^VIX"]
    rebalance = "W"
    lookback = 15

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if VIX not in prices.columns:
            return {}
        vix = prices[VIX].dropna()
        if vix.empty or not np.isfinite(float(vix.iloc[-1])):
            return {}
        g = min(MAX_SCALE, max(MIN_SCALE, float(vix.iloc[-1]) / VIX_BASE))

        stocks = prices.drop(columns=[VIX])
        window = stocks.iloc[-(HORIZON + 1):]
        if len(window) < HORIZON + 1:
            return {VIX: 0.0}
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] == 0:
            return {VIX: 0.0}

        ret = window.iloc[-1] / window.iloc[0] - 1.0
        ret = ret[np.isfinite(ret)]
        dev = ret - ret.mean()
        norm = float(dev.abs().sum())
        if not np.isfinite(norm) or norm <= 0.0:
            return {VIX: 0.0}

        w = -g * dev / norm
        gross = float(w.abs().sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross) * (1.0 - 1e-12)

        out = {str(t): float(x) for t, x in w.items() if x != 0.0}
        out[VIX] = 0.0
        return out
