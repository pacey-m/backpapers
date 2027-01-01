"""Six-month winner-minus-loser momentum across futures markets.

Paper: Lekhal, M. and El Oubani, A. (2020), "Does the Adaptive Market Hypothesis
explain the evolution of emerging markets efficiency? Evidence from the Moroccan
financial market", Heliyon. doi:10.1016/j.heliyon.2020.e04429
(The paper ranks Casablanca stocks; this applies its ranking rule to CME futures.)

Rules (meta.json "rules"):
1. Universe: the 35 futures listed in instruments, ranked together in one
   cross-section. Use back-adjusted daily closes and only price ratios.
2. At the last session of each month t, compute each market's six-month
   formation return over months t-6 to t-1, skipping month t: last close of
   month t-1 divided by last close of month t-7, minus 1.
3. Sort the markets with a valid formation return into quintiles. The winners
   are the top fifth and the losers the bottom fifth, each with round(N/5)
   markets (7 per side when all 35 are available). The selection formed at
   month t buys the winners and sells short the losers.
4. Within each monthly selection, weight markets equally: winners share +100% of
   NAV in notional and losers share -100%. No volatility scaling, trend filter
   or stop is applied.
5. Hold each selection for six months (K = 6) using overlapping portfolios. At
   each month-end the target weight of a market is the simple average of its
   weights in the six selections formed at month-ends t, t-1, ..., t-5, each
   ranked on its own formation window. Offsetting long and short weights net
   out, and the weights are reset to these targets every month.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. With m[0] the current month, the selection formed k months ago
  (k = 0..5) ranks on m[k+1] / m[k+7] - 1, so 13 month-ends are needed.
* A formation return is valid only if both closes are present and positive. A
  selection with fewer than 5 valid markets cannot be formed. Until all six
  selections can be formed, no positions are held.
* Ties are broken by the order of the instruments list (earlier ranks higher).
* A market with no price on the decision date gets target weight 0, applied
  after averaging; the other weights are not rescaled.
* Averaged weights are rounded to 12 decimals so that offsetting positions net
  to exactly zero.
* The engine's forced initial decision is not a month-end; there the latest
  close stands in for the current month-end.
* lookback = 290 sessions always contains at least 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 6
SKIP_MONTHS = 1
HOLDING_MONTHS = 6
QUANTILES = 5
SIDE_EXPOSURE = 1.0
MONTH_ENDS_NEEDED = HOLDING_MONTHS + SKIP_MONTHS + FORMATION_MONTHS


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = 290

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices.reindex(columns=self.universe)
        month_end = closes.groupby(closes.index.to_period("M")).last()
        if len(month_end) < MONTH_ENDS_NEEDED:
            return {}

        total = pd.Series(0.0, index=self.universe)
        for age in range(HOLDING_MONTHS):
            end_row = -1 - age - SKIP_MONTHS
            end = month_end.iloc[end_row]
            start = month_end.iloc[end_row - FORMATION_MONTHS]
            valid = (end > 0.0) & (start > 0.0)
            returns = end[valid] / start[valid] - 1.0
            if len(returns) < QUANTILES:
                return {}
            count = int(round(len(returns) / QUANTILES))
            ranked = returns.sort_values(ascending=False, kind="stable")
            total.loc[ranked.index[:count]] += SIDE_EXPOSURE / count
            total.loc[ranked.index[-count:]] -= SIDE_EXPOSURE / count

        target = total / HOLDING_MONTHS
        latest = closes.iloc[-1]
        return {
            t: (round(float(target[t]), 12) if pd.notna(latest[t]) else 0.0)
            for t in self.universe
        }
