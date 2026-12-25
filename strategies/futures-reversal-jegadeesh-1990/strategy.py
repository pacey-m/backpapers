"""One-month reversal across futures markets.

Paper: Jegadeesh, N. (1990), "Evidence of Predictable Behavior of Security
Returns", The Journal of Finance 45(3), 881-898.
doi:10.1111/j.1540-6261.1990.tb05110.x
(The paper studies US stocks; applying it to futures is an extension.)

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using only closes up to and
   including that date.
2. For each future, compute the one-month return: the close on the decision date
   divided by the close on the last session of the previous calendar month,
   minus 1.
3. For each future, compute recent volatility as the sample standard deviation of
   its last 60 daily simple returns, multiplied by the square root of 252.
4. A future is eligible if it has a close on both month-end dates, at least 40
   valid daily returns among the last 60, and a volatility above zero. If fewer
   than 9 futures are eligible, hold no positions.
5. The score of each eligible future is its one-month return divided by its
   annualised volatility.
6. Sort the eligible futures by score from lowest to highest. With N eligible
   futures, let k be N divided by 3, rounded down. Go long the k lowest scores
   (past losers) and short the k highest scores (past winners). The rest get
   zero weight.
7. Within each leg, weights are proportional to 1 divided by the larger of the
   future's annualised volatility and 5%.
8. Scale the long leg so its weights sum to +100% of NAV and the short leg so its
   weights sum to -100% of NAV (gross exposure 200%, net notional zero).
9. Hold these weights until the next month-end rebalance.

Implementation notes
* The previous month-end is the last row of ``prices`` in the previous calendar
  month. The decision date is the last row.
* Daily returns are computed on each future's own non-missing closes (no
  forward-fill). "The last 60" means the returns dated in the last 60 rows
  (sessions) of ``prices``, of which at least 40 must be valid.
* A future is ineligible if any ratio used for it (the one-month return or a
  daily return in the volatility window) involves a non-positive price.
* Score ties are broken by ticker name.
* The engine's one forced initial decision is not a month-end; the same rules
  apply to it, with the latest close as the decision-date close.
* lookback = 80 sessions covers the 60 returns and the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
MIN_RETURNS = 40
MIN_ELIGIBLE = 9
VOL_FLOOR = 0.05
LEG_WEIGHT = 1.0
ANNUALISATION = 252.0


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
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        previous_month = prices.index[-1].to_period("M") - 1
        previous_rows = prices.index[prices.index.to_period("M") == previous_month]
        if len(previous_rows) == 0:
            return target
        previous_end = previous_rows[-1]
        window = prices.index[-VOL_WINDOW:]

        vols: dict[str, float] = {}
        scores: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            if prices.index[-1] not in closes.index or previous_end not in closes.index:
                continue
            end_close = float(closes.loc[prices.index[-1]])
            start_close = float(closes.loc[previous_end])
            if end_close <= 0.0 or start_close <= 0.0:
                continue

            prior = closes.shift(1)
            daily = closes / prior - 1.0
            recent = daily[daily.index.isin(window)].dropna()
            if len(recent) < MIN_RETURNS:
                continue
            if (closes.loc[recent.index] <= 0.0).any() or (prior.loc[recent.index] <= 0.0).any():
                continue

            vol = float(recent.std(ddof=1)) * math.sqrt(ANNUALISATION)
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            vols[ticker] = vol
            scores[ticker] = (end_close / start_close - 1.0) / vol

        if len(scores) < MIN_ELIGIBLE:
            return target

        ranked = sorted(scores, key=lambda t: (scores[t], t))
        k = len(ranked) // 3
        for leg, sign in ((ranked[:k], 1.0), (ranked[-k:], -1.0)):
            inverse = {t: 1.0 / max(vols[t], VOL_FLOOR) for t in leg}
            total = sum(inverse.values())
            for t in leg:
                target[t] = sign * LEG_WEIGHT * inverse[t] / total
        return target
