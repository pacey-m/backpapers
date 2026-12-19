"""Tax-loss seasonality: year-end losers minus winners (S&P 500).

Paper: Karki, D. and Ghimire, B. (2016), "Explaining Stock Returns in Nepal:
Application of Single and Multi-factor models", Journal of Finance and
Investment Analysis 5(3). https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html

Rules (meta.json "rules"):
1. Decisions are taken at month-end only; the strategy is flat except between
   the November month-end and the January month-end.
2. At the last session of November, compute each current S&P 500 member's
   return from the last session of the previous December to that date. Use
   only members with a full price history over that span.
3. Rank the stocks by that return. Go long the bottom 10% (worst losers) with
   equal weights totalling +0.5, and short the top 10% (best winners) with
   equal weights totalling -0.5.
4. At the last session of December, keep the same positions with no
   re-ranking (hold; no change).
5. At the last session of January, close all positions and hold cash until
   the next November month-end.
6. Trades execute at the next session's close under the engine's standard
   convention. Gross exposure is 1.0 and the strategy is dollar-neutral, in
   the market about 2 months of every 12.

Implementation notes
* November month-end: rank and enter. Any December decision: return None
  (keep everything; stocks that left the index are sold by the engine). Every
  other decision (January month-end and the flat months): return {} (flat).
* The engine's forced first decision (late December 2017) is not a November
  month-end, so the strategy simply stays flat until November 2018.
* Base price = close of the last session of the previous calendar year found
  in the window. "Full price history" = no missing or non-positive close on any
  session from the base date to the decision date.
* Decile size = floor(10% of eligible stocks), at least 1. If fewer than 50
  stocks are eligible, the year is skipped (stay flat), per the extraction notes.
* Ties are broken by ticker (alphabetical) for determinism.
* lookback = 260 sessions covers the ~232 sessions from the prior December's
  last session to the November month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

DECILE = 0.10
LONG_TOTAL = 0.5
SHORT_TOTAL = -0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = ctx.date.month
        if month == 12:
            return None  # hold December positions unchanged
        if month != 11 or not ctx.is_month_end:
            return {}  # flat (closes positions at the January month-end)

        idx = prices.index
        prev_dec = idx[(idx.year == ctx.date.year - 1) & (idx.month == 12)]
        if len(prev_dec) == 0:
            return {}
        base_date = prev_dec[-1]

        span = prices.loc[base_date:]
        complete = span.notna().all() & (span > 0).all()
        eligible = complete[complete].index
        if len(eligible) < MIN_STOCKS:
            return {}

        ret = (span[eligible].iloc[-1] / span[eligible].iloc[0] - 1.0).sort_index()
        n = max(1, int(len(ret) * DECILE))

        losers = ret.sort_values(kind="mergesort").index[:n]
        winners = (-ret).sort_values(kind="mergesort").index[:n]

        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = LONG_TOTAL / n
        for t in winners:
            out[str(t)] = SHORT_TOTAL / n
        return out
