"""Leave-one-out foreign signal country ETF long-short.

Paper: Wu, D. (2026), "International Transmission of Investor Sentiment:
Evidence from Stock Returns and Market Risk", Business Administration and
Management Journal Review.
https://so01.tci-thaijo.org/index.php/bahcuojs/article/view/286113

Rules (meta.json "rules"):
1. Universe: SPY, EWG, EWU, EWJ, EWL, EWA, EWC.
2. On the last session of each week, compute each ETF's one-week return from
   the last close to the close five sessions earlier (or the previous week's
   last close).
3. For each country i, the foreign signal F_i is the equal-weighted mean of the
   weekly returns of the other six ETFs (leave-one-out).
4. Rank countries by F_i. Go long the top 2 at +0.25 each and short the bottom
   2 at -0.25 each. The other three get 0. Gross exposure is 1.0 and net
   exposure is 0.
5. Hold for one week, then re-rank. Trades execute at the next session's close.

Implementation notes
* Following the extraction notes, the weekly return is the decision date's
  close divided by the previous calendar week's last close, minus 1. Weeks are
  grouped by calendar week in the window; the decision date's close is the last
  row of the current week. (The engine's forced first decision is not a
  week-end; there the latest close stands in for the current week's close.)
* If the window holds no prior week, or any return is missing or not finite,
  the portfolio is flat.
* Ranking: F_i descending, ties broken by ticker in alphabetical order. The
  top 2 of that ordering are long and the bottom 2 are short.
* Note: F_i = (sum of all returns - r_i) / 6, so ranking by F_i is the same as
  ranking by -r_i (a one-week cross-sectional reversal). Implemented as stated.
* lookback = 20 sessions always contains the previous week's last close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LONG = 2
N_SHORT = 2
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["SPY", "EWG", "EWU", "EWJ", "EWL", "EWA", "EWC"]
    rebalance = "W"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        week_last = prices.groupby(prices.index.to_period("W")).last()
        if len(week_last) < 2:
            return {}
        rets = week_last.iloc[-1] / week_last.iloc[-2] - 1.0
        r = {t: float(rets[t]) for t in self.universe}
        if any(not math.isfinite(v) for v in r.values()):
            return {}

        n = len(self.universe)
        total = sum(r.values())
        foreign = {t: (total - r[t]) / (n - 1) for t in self.universe}

        ranked = sorted(self.universe, key=lambda t: (-foreign[t], t))
        out = {t: 0.0 for t in self.universe}
        for t in ranked[:N_LONG]:
            out[t] = LEG_WEIGHT
        for t in ranked[-N_SHORT:]:
            out[t] = -LEG_WEIGHT
        return out
