"""Value and momentum combination across futures asset classes.

Paper: Cooper, I., Mitrache, A. and Priestley, R. (2020), "A Global
Macroeconomic Risk Model for Value, Momentum, and Other Asset Classes",
Journal of Financial and Quantitative Analysis. doi:10.1017/s0022109020000824

Rules (meta.json "rules"):
1. Groups: equity indices (ES, NQ, RTY, YM); Treasuries (ZT, ZF, ZN, ZB);
   commodities (CL, NG, GC, SI, HG, ZC, ZS, ZW); currencies (6E, 6J, 6B, 6A,
   6C, 6S).
2. At each month-end, for each future compute momentum = log(P[t-21]/P[t-252])
   in sessions (12-1 month). Compute the value proxy = -log(P[t-252]/P[t-504]),
   the negative of the return over the prior year (the previous ~2 years of
   history stand in for the paper's 5-year reversal).
3. Within each group, convert momentum and value to cross-sectional z-scores
   (mean 0, standard deviation 1) across the group's members, and average them
   50/50 into a composite score.
4. Within each group, go long the top third of markets by composite score and
   short the bottom third (at least 1 each; with 4 members, 1 long and 1 short;
   with 8 members, 3 and 3). Weights are equal within the long and short legs.
5. Each group gets 25% of total gross exposure, so the portfolio has gross
   exposure 1.0: 0.125 per leg per group, long and short sides balanced. The
   portfolio is dollar-neutral within each group.
6. Hold until the next month-end rebalance. A market needs at least 504
   sessions of history to be eligible; if it lacks that history it is skipped.

Implementation notes
* P[t] is the decision date's close (the last row), so P[t-k] is
  prices.iloc[-1-k]; lookback = 505 rows covers P[t-504]. Prices are
  back-adjusted, so only log ratios of one ticker's own prices are used.
* Eligibility is judged on each decision date: a market is eligible when its
  prices at t-21, t-252 and t-504 are all finite and positive.
* Z-scores use the population standard deviation (ddof=0) across the group's
  eligible members; if the standard deviation is zero that signal's z-score is 0.
* Leg size per group is max(1, round(n/3)) with n eligible members (Python
  round). A group with fewer than 2 eligible markets stays flat; its 25% sleeve
  is not redistributed, so gross exposure can then be below 1.0.
* Ties in the composite score are broken by ticker name.
* The engine's forced first decision (not a month-end) uses the same rules.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GROUPS = [
    ["ES=F", "NQ=F", "RTY=F", "YM=F"],
    ["ZT=F", "ZF=F", "ZN=F", "ZB=F"],
    ["CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F"],
    ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F"],
]
SKIP = 21
MOM_LAG = 252
VAL_LAG = 504
LEG_GROSS = 0.125  # per leg per group (25% gross per group)


def _zscore(x: pd.Series) -> pd.Series:
    sd = float(x.std(ddof=0))
    if not math.isfinite(sd) or sd <= 0.0:
        return pd.Series(0.0, index=x.index)
    return (x - float(x.mean())) / sd


class Strategy(BaseStrategy):
    universe = [t for g in GROUPS for t in g]
    rebalance = "M"
    lookback = VAL_LAG + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < VAL_LAG + 1:
            return out
        p21 = prices.iloc[-1 - SKIP]
        p252 = prices.iloc[-1 - MOM_LAG]
        p504 = prices.iloc[-1 - VAL_LAG]

        for group in GROUPS:
            mom: dict[str, float] = {}
            val: dict[str, float] = {}
            for t in group:
                a, b, c = float(p21[t]), float(p252[t]), float(p504[t])
                if not all(math.isfinite(v) and v > 0.0 for v in (a, b, c)):
                    continue
                mom[t] = math.log(a / b)
                val[t] = -math.log(b / c)
            n = len(mom)
            if n < 2:
                continue
            m = pd.Series(mom)
            v = pd.Series(val)
            score = 0.5 * _zscore(m) + 0.5 * _zscore(v)
            score = score.replace([np.inf, -np.inf], np.nan).fillna(0.0)
            ranked = sorted(score.index, key=lambda t: (-float(score[t]), t))
            k = max(1, round(n / 3))
            w = LEG_GROSS / k
            for t in ranked[:k]:
                out[t] = float(w)
            for t in ranked[-k:]:
                out[t] = float(-w)
        return out
