"""Tactical asset allocation with canary crash protection.

Paper: Prior, F., Vizuete-Luciano, E., Cruz-Zayash, A. and Ferrer-Canteli, M.
(2026), "The long-term efficiency of tactical asset allocation: Evidence from 86
systematic strategies (1995-2025)", International Review of Economics & Finance.
doi:10.1016/j.iref.2026.105748

The rule tested here was chosen as representative (modelled on Keller and
Keuning's Defensive Asset Allocation); see meta.json "replication".

Rules (meta.json "rules"):
1. Decide on the last session of each month. For each ETF, take its month-end
   adjusted closes: p0 is the current month-end close and p1, p3, p6, p12 are the
   month-end closes 1, 3, 6 and 12 months earlier.
2. Momentum score = 12*(p0/p1 - 1) + 4*(p0/p3 - 1) + 2*(p0/p6 - 1)
   + 1*(p0/p12 - 1).
3. Warning count b = the number of the two canary ETFs, VWO and BND, whose
   momentum score is zero or negative (0, 1 or 2).
4. Defensive share of the portfolio = b/2: 0% if b = 0, 50% if b = 1, 100% if
   b = 2. The risky share is the rest.
5. Risky share: rank the twelve risky ETFs (SPY, IWM, QQQ, VGK, EWJ, VWO, VNQ,
   GSG, GLD, TLT, HYG, LQD) by momentum score. If b = 0, hold the top 6 at 1/6
   each. If b = 1, hold the top 3 at 1/6 each. If b = 2, hold none.
6. Defensive share: if b is 1 or 2, put the whole defensive share into the one
   ETF among SHY, IEF and LQD with the highest momentum score, even if that score
   is negative.
7. If LQD is chosen both as a risky holding and as the defensive holding, add the
   two weights together.
8. The strategy is long only, with no leverage; weights sum to 100%. Weights are
   reset to these targets at every month-end.

Implementation notes
* Month-end closes are the last close of each calendar month in the window, and
  the decision date's close is p0. (The engine's one forced initial decision is
  not a month-end; there the latest close stands in for p0.)
* All weights are zero until every one of the 15 ETFs has 13 month-end closes.
* Ranking ties are broken by the order in which the rules list the tickers.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RISKY = ["SPY", "IWM", "QQQ", "VGK", "EWJ", "VWO", "VNQ", "GSG", "GLD", "TLT", "HYG", "LQD"]
DEFENSIVE = ["SHY", "IEF", "LQD"]
CANARIES = ["VWO", "BND"]
MONTHS_NEEDED = 13
SLOT = 1.0 / 6.0
# Number of risky ETFs held, by warning count b.
TOP_N = {0: 6, 1: 3, 2: 0}


class Strategy(BaseStrategy):
    universe = [
        "SPY", "IWM", "QQQ", "VGK", "EWJ", "VWO", "VNQ", "GSG",
        "GLD", "TLT", "HYG", "LQD", "IEF", "SHY", "BND",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTHS_NEEDED:
            return target
        recent = month_end.iloc[-MONTHS_NEEDED:]
        if recent.isna().any().any():
            return target

        p0 = recent.iloc[-1]
        score = (
            12.0 * (p0 / recent.iloc[-2] - 1.0)
            + 4.0 * (p0 / recent.iloc[-4] - 1.0)
            + 2.0 * (p0 / recent.iloc[-7] - 1.0)
            + 1.0 * (p0 / recent.iloc[-13] - 1.0)
        )

        warnings = sum(1 for t in CANARIES if score[t] <= 0.0)

        # sorted() is stable, so tied scores keep the listed order.
        ranked = sorted(RISKY, key=lambda t: -float(score[t]))
        for ticker in ranked[:TOP_N[warnings]]:
            target[ticker] += SLOT

        if warnings > 0:
            # max() returns the first of tied scores, in the listed order.
            best = max(DEFENSIVE, key=lambda t: float(score[t]))
            target[best] += warnings / 2.0

        return target
