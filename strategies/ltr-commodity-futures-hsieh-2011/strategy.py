"""Long-term reversal in commodity futures.

Paper: Hsieh, H.-H. and Hodnett, K. (2011), "Tests of the Overreaction
Hypothesis and the Timing of Mean Reversals on the JSE Securities Exchange
(JSE): the Case of South Africa", Journal of Applied Finance and Banking 1(1),
107-130. https://www.econstor.eu/bitstream/10419/49035/1/665966563.pdf

Rules (meta.json "rules"):
1. Trade 20 commodity futures (front contracts): CL, NG, RB, HO, GC, SI, HG,
   PL, PA, ZC, ZS, ZW, ZM, ZL, LE, HE, KT, YO, CJ and TT. Decide on the last
   session of each month and re-form both portfolios every month, with no
   overlapping holdings.
2. For each market, compute the formation return as the back-adjusted close on
   the decision date divided by the close on the last session of the month 32
   months earlier, minus 1, with no skipped month. The paper uses 60 months; 32
   months (our choice) is the longest that fits the available history.
3. Rank all markets with a valid formation return. The winner portfolio is the
   top fifth and the loser portfolio the bottom fifth (4 markets each when all
   20 are available), mirroring the paper's 20 of 100 shares; markets are
   equally weighted within each portfolio.
4. Go long the loser portfolio with total notional equal to 100% of NAV (+25%
   per market with 4 names) and short the winner portfolio with total notional
   equal to 100% of NAV (-25% per market). All other markets get zero weight,
   and both sides are reset to these sizes each month.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. The current month's value is the decision date's close. (The engine's
  one forced initial decision is not a month-end; there the latest close and the
  month 32 calendar months before its month are used.)
* A market is valid only if it has a close in both the base month and the
  current month, and its base price is positive.
* The number of markets per side is k = max(1, round(N_valid / 5)), weighted
  +1/k (losers) and -1/k (winners). With fewer than 5 valid markets, nothing is
  held.
* Markets are ranked once, ascending, with ties kept in universe order, so a
  market can never be in both portfolios.
* lookback = 700 sessions covers the 32 months back to the base month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 32
BUCKETS = 5
MIN_VALID = 5
SIDE_NOTIONAL = 1.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current_month = month_end.index[-1]
        base_month = current_month - FORMATION_MONTHS
        if base_month not in month_end.index:
            return {}

        now = month_end.loc[current_month]
        base = month_end.loc[base_month]
        formation = {
            t: float(now[t] / base[t] - 1.0)
            for t in self.universe
            if pd.notna(now[t]) and pd.notna(base[t]) and base[t] > 0
        }
        if len(formation) < MIN_VALID:
            return {}

        ranked = sorted(formation, key=formation.get)
        k = max(1, round(len(ranked) / BUCKETS))
        size = SIDE_NOTIONAL / k

        target = {t: 0.0 for t in self.universe}
        for t in ranked[:k]:
            target[t] = size
        for t in ranked[-k:]:
            target[t] = -size
        return target
