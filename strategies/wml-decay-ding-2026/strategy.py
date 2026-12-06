"""Winners-minus-losers stock momentum (post-publication factor replication).

Paper: Ding, M. (2026), "Post-Publication Decay of Classic Asset-Pricing
Factors: An Updated International Replication through 2026", Zenodo.
doi:10.5281/zenodo.24852975

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, the stocks that are members of
   the S&P 500 on that date.
2. Rebalance on the last NYSE session of each month.
3. For each member, take month-end closing prices (the close on the last
   session of each calendar month). The momentum score is the return from the
   month-end 12 months before the current one to the month-end 1 month before
   the current one: P(m-1) / P(m-12) - 1. The most recent month is skipped.
4. Exclude members without a valid price at both of those month-ends, or with
   missing prices at the current date.
5. Rank the remaining stocks by momentum score. The top 30% (rounded down, at
   least 1) are winners and the bottom 30% are losers.
6. Long leg: total weight +0.5 of NAV, split equally across the winners. Short
   leg: total weight -0.5 of NAV, split equally across the losers. The
   portfolio is dollar-neutral with gross exposure 1.0.
7. All other stocks get weight 0. The positions are held until the next
   month-end rebalance, when the portfolio is fully rebuilt.

Implementation notes
* Month-ends are the last session of each calendar month in the price window
  (the session dates, not per-column last valid values). Every month group
  except the latest ends on its true last session; the latest group ends on
  the decision date, which is month-end m. On the engine's forced first
  decision (not a month-end) the decision date stands in for month-end m.
* P(m-1) is the close on the 2nd-to-last month-end in the window and P(m-12)
  the close on the 13th-to-last. If the window holds fewer than 13 month-ends,
  or fewer than 2 stocks have valid scores, the strategy holds nothing.
* A score is valid only if both month-end prices and the current price are
  finite and P(m-12) > 0.
* n = max(1, floor(0.3 * N)) per leg. Ties are broken by ticker (ascending)
  so results are deterministic; with N >= 2 no stock can be in both legs.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP_MONTHS = 1
FORMATION_MONTHS = 12
LEG_FRACTION = 0.30
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        dates = pd.Series(prices.index, index=prices.index)
        month_ends = dates.groupby(prices.index.to_period("M")).max()
        if len(month_ends) < FORMATION_MONTHS + 1:
            return {}

        p_recent = prices.loc[month_ends.iloc[-1 - SKIP_MONTHS]]
        p_old = prices.loc[month_ends.iloc[-1 - FORMATION_MONTHS]]
        p_now = prices.iloc[-1]

        valid = p_recent.notna() & p_old.notna() & p_now.notna() & (p_old > 0)
        score = (p_recent[valid] / p_old[valid] - 1.0)
        score = score[score.map(math.isfinite)]
        n_valid = len(score)
        if n_valid < 2:
            return {}

        n = max(1, int(math.floor(LEG_FRACTION * n_valid)))
        frame = pd.DataFrame({"ticker": score.index.astype(str), "score": score.to_numpy()})

        winners = frame.sort_values(["score", "ticker"], ascending=[False, True]).head(n)["ticker"]
        losers = frame.sort_values(["score", "ticker"], ascending=[True, True]).head(n)["ticker"]

        out: dict[str, float] = {}
        for t in winners:
            out[str(t)] = LEG_WEIGHT / n
        for t in losers:
            out[str(t)] = -LEG_WEIGHT / n
        return out
