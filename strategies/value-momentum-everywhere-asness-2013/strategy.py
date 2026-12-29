"""Value and Momentum Everywhere (futures, price-only value proxy).

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985.
doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. Groups: equity (ES, NQ, RTY, YM), bonds (ZT, ZF, ZN, ZB), currencies (6E, 6J,
   6B, 6A, 6C, 6S, 6N), commodities (CL, NG, GC, SI, HG, ZC, ZS, ZW, LE, KT, CJ, TT).
2. At each month-end, for each market compute momentum = back-adjusted price
   return from 252 sessions ago to 21 sessions ago (12-1 months).
3. Value proxy = minus the return from 650 sessions ago to 126 sessions ago
   (long-term reversal, standing in for the paper's 5-year reversal; shortened
   to fit the history window).
4. Within each group, convert momentum and value to cross-sectional ranks,
   standardise each to zero mean and unit standard deviation, and average them
   50/50 into a combined score.
5. Subtract the group mean score so the group is dollar-neutral. Scale the
   weights so the sum of absolute weights in each group is 0.45, giving total
   gross exposure of 1.8.
6. Hold these weights until the next month-end. Drop a market without enough
   history from its group's ranking on that date. If a group has fewer than 3
   valid markets, give it zero weight.

Implementation notes
* "N sessions ago" is the row N before the decision date's row, i.e.
  ``prices.iloc[-1 - N]``. Returns are ratios of back-adjusted prices, never
  level differences. A market is skipped if either price of either signal is
  missing, non-finite or not positive.
* Ranks are average ranks (ties share the mean rank). Standardisation uses the
  population standard deviation (ddof=0) across the group's valid markets; if
  all ranks in a group are tied the standardised signal is 0.
* If a group's demeaned scores are all zero, the group gets zero weight.
* lookback = 660 sessions covers the 651 rows needed for the 650-session lag.
  The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GROUPS = {
    "equity": ["ES=F", "NQ=F", "RTY=F", "YM=F"],
    "bonds": ["ZT=F", "ZF=F", "ZN=F", "ZB=F"],
    "currencies": ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6N=F"],
    "commodities": ["CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F",
                    "ZW=F", "LE=F", "KT=F", "CJ=F", "TT=F"],
}
MOM_START, MOM_END = 252, 21
VAL_START, VAL_END = 650, 126
GROUP_GROSS = 0.45
MIN_MARKETS = 3


def _ret(series: pd.Series, start: int, end: int) -> float:
    """Return from `start` sessions ago to `end` sessions ago (NaN if invalid)."""
    if len(series) < start + 1:
        return math.nan
    p0 = float(series.iloc[-1 - start])
    p1 = float(series.iloc[-1 - end])
    if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0 or p1 <= 0.0:
        return math.nan
    return p1 / p0 - 1.0


def _zscore_rank(x: pd.Series) -> pd.Series:
    ranks = x.rank(method="average")
    std = float(ranks.std(ddof=0))
    if not math.isfinite(std) or std <= 0.0:
        return pd.Series(0.0, index=x.index)
    return (ranks - ranks.mean()) / std


class Strategy(BaseStrategy):
    universe = [t for group in GROUPS.values() for t in group]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        for tickers in GROUPS.values():
            mom = {}
            val = {}
            for t in tickers:
                if t not in prices.columns:
                    continue
                m = _ret(prices[t], MOM_START, MOM_END)
                v = _ret(prices[t], VAL_START, VAL_END)
                if math.isfinite(m) and math.isfinite(v):
                    mom[t] = m
                    val[t] = -v
            if len(mom) < MIN_MARKETS:
                continue
            score = 0.5 * _zscore_rank(pd.Series(mom)) + 0.5 * _zscore_rank(pd.Series(val))
            score = score - score.mean()
            gross = float(score.abs().sum())
            if not math.isfinite(gross) or gross <= 0.0:
                continue
            scaled = score * (GROUP_GROSS / gross)
            for t, w in scaled.items():
                out[t] = float(w)
        return out
