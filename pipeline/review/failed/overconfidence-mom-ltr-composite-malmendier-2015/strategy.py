"""Overconfidence composite: momentum plus long-term reversal in S&P 500 stocks.

Paper: Malmendier, U. M. and Taylor, T. (2015), "On the Verges of
Overconfidence", Journal of Economic Perspectives 29(4), 3-8.
doi:10.1257/jep.29.4.3

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, with adjusted daily
   closes.
2. At each month-end (last session of the month), compute for each stock
   mom = close[t-21] / close[t-252] - 1 (12-1 month momentum, skipping the
   latest month), and rev = close[t-252] / close[t-504] - 1 where history
   allows (months 13-24 return). Use 21 sessions per month. Drop stocks
   missing either value.
3. Cross-sectionally rank each variable in percentiles from 0 to 1.
   Score = rank(mom) + (1 - rank(rev)).
4. Go long the top decile by score with equal weights totalling +1.0 and short
   the bottom decile with equal weights totalling -1.0 (gross exposure 2.0).
5. Hold until the next month-end, then recompute and rebalance. The portfolio
   is fully long-short and holds no cash buffer beyond that.

Implementation notes
* close[t-k] is the row k positions before the decision date's row
  (prices.iloc[-1 - k]).
* Data limit ("where history allows"): SP500 prices start 2016-01-04, so the
  engine allows a lookback of at most 502 rows. close[t-504] would need 505
  rows, which the engine cannot supply. The reversal leg therefore uses the
  oldest close the window allows, close[t-501] (lookback = 502), i.e.
  rev = close[t-252] / close[t-501] - 1 (about months 13-24; 249 sessions
  instead of 252). This is the only change forced by the data.
* A stock is kept only if its closes at t-21, t-252 and the oldest offset are
  present and positive (i.e. a full window of history).
* Percentile ranks are (rank - 1) / (n - 1) with average ranks for ties, so
  they run from 0 to 1.
* Decile size is floor(10% of the ranked stocks), at least 1 per leg. Ties in
  the score are broken by ticker so the selection is deterministic.
* The engine's forced first decision (not a month-end) uses the same rule.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21          # t-21: skip the latest month
YEAR = 252         # t-252: 12 months
TWO_YEARS = 504    # t-504: 24 months, as far back as history allows
MAX_LOOKBACK = 502 # engine limit for the SP500 universe
DECILE = 0.10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = MAX_LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        far = min(TWO_YEARS, len(prices) - 1)
        if far <= YEAR:
            return {}
        p_skip = prices.iloc[-1 - SKIP]
        p_year = prices.iloc[-1 - YEAR]
        p_two = prices.iloc[-1 - far]

        mom = p_skip / p_year - 1.0
        rev = p_year / p_two - 1.0
        valid = (p_skip > 0) & (p_year > 0) & (p_two > 0) & mom.notna() & rev.notna()
        mom = mom[valid]
        rev = rev[valid]
        n = len(mom)
        if n < 2:
            return {}

        rank_mom = (mom.rank(method="average") - 1.0) / (n - 1)
        rank_rev = (rev.rank(method="average") - 1.0) / (n - 1)
        score = rank_mom + (1.0 - rank_rev)

        table = pd.DataFrame({"ticker": score.index.astype(str), "score": score.to_numpy()})
        table = table.sort_values(["score", "ticker"], ascending=[False, True], kind="mergesort")
        k = max(1, int(math.floor(DECILE * n)))
        longs = list(table["ticker"].iloc[:k])
        shorts = list(table["ticker"].iloc[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = 1.0 / len(longs)
        for t in shorts:
            out[t] = -1.0 / len(shorts)
        return out
