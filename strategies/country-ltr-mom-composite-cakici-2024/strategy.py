"""Country ETF long-term reversal plus momentum composite.

Paper: Cakici, N. and Zaremba, A. (2024), "What drives stock returns across
countries? Insights from machine learning models", International Review of
Financial Analysis. doi:10.1016/j.irfa.2024.103569

Rules (meta.json "rules"):
1. Universe: the 20 ETFs listed in instruments, each representing one country
   (SPY stands for the US). Use month-end adjusted closes, with a month taken
   as 21 sessions.
2. At each month-end, compute momentum as the return from the close 252
   sessions ago to the close 21 sessions ago (12-1 month).
3. Compute long-term reversal as minus the return from the close 630 sessions
   ago to the close 252 sessions ago (roughly months t-30 to t-12). A past
   loser therefore gets a high score.
4. Convert each signal to a cross-sectional rank (percentile) across ETFs that
   have all the needed history. Composite score = 0.5*momentum rank +
   0.5*reversal rank.
5. Go long the 5 ETFs with the highest composite score at +0.2 each (total
   +1.0). Go short the 5 with the lowest composite score at -0.2 each (total
   -1.0). All other ETFs get weight 0. Gross exposure is 2.
6. Rebalance monthly at the last session of the month; trades execute at the
   next close.

Implementation notes
* "The close N sessions ago" is prices.iloc[-1 - N]; the decision date's close
  is the last row. The 630-session reversal needs 631 rows, so lookback = 640.
* An ETF is eligible only if its closes 21, 252 and 630 sessions ago are all
  present and positive (it has 630+ sessions of history). If fewer than 10 ETFs
  are eligible, no positions are held.
* Percentile ranks use pandas rank(pct=True) (ties get the average rank).
  Ties in the composite score are broken by the order of the universe list
  (stable sort), for both the long and the short leg.
* The engine's forced first decision is not a month-end; the same rules are
  applied there using the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
MOM_START = 252
REV_START = 630
N_SIDE = 5
LEG_WEIGHT = 0.2
MIN_ELIGIBLE = 10


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWZ", "EWY",
        "EWT", "EWW", "EWQ", "EWI", "EWP", "EWL", "EWD", "EWN", "EZA", "INDA",
    ]
    rebalance = "M"
    lookback = 640

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < REV_START + 1:
            return out
        cols = [t for t in self.universe if t in prices.columns]
        p_skip = prices[cols].iloc[-1 - SKIP]
        p_mom = prices[cols].iloc[-1 - MOM_START]
        p_rev = prices[cols].iloc[-1 - REV_START]

        valid = (
            p_skip.notna() & p_mom.notna() & p_rev.notna()
            & (p_skip > 0) & (p_mom > 0) & (p_rev > 0)
        )
        eligible = [t for t in cols if bool(valid[t])]
        if len(eligible) < MIN_ELIGIBLE:
            return out

        mom = p_skip[eligible] / p_mom[eligible] - 1.0
        rev = -(p_mom[eligible] / p_rev[eligible] - 1.0)
        composite = 0.5 * mom.rank(pct=True) + 0.5 * rev.rank(pct=True)

        scores = composite.to_numpy(dtype=float)
        long_idx = np.argsort(-scores, kind="stable")[:N_SIDE]
        short_idx = np.argsort(scores, kind="stable")[:N_SIDE]
        for i in long_idx:
            out[eligible[int(i)]] = LEG_WEIGHT
        for i in short_idx:
            out[eligible[int(i)]] = -LEG_WEIGHT
        return out
