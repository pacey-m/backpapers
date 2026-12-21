"""Keynes-style value proxy: long-term loser minus winner in S&P 500 stocks.

Paper: Chambers, D. and Dimson, E. (2013), "Retrospectives: John Maynard Keynes,
Investment Innovator", Journal of Economic Perspectives 27(3), 213-228.
doi:10.1257/jep.27.3.213

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using the last session of
   each month.
2. For each stock with at least 480 sessions of history, compute the return
   from 480 sessions ago to 21 sessions ago (skipping the latest month).
3. Rank stocks by this return. Long the lowest 10% (at least 10 stocks) in
   equal weights summing to +1.0.
4. Short the highest 10% in equal weights summing to -1.0.
5. All other stocks have weight 0. Rebalance monthly; gross exposure is 2.0
   and net exposure is 0.

Implementation notes
* "480 sessions ago" is the close at row -481 and "21 sessions ago" the close
  at row -22, so lookback = 481 rows (within the ~500-row index history limit).
* A stock qualifies only if it has no NaN anywhere in the 481-row window (it
  listed early enough to have the full history), as the extraction notes say.
  Prices must also be positive at the start of the window.
* Decile size n = max(10, floor(0.1 * N)) with N the number of qualifying
  stocks; the same n is used for the long and the short leg. If fewer than
  2n stocks qualify (or the window is short), the portfolio is flat.
* Ties are broken deterministically by ticker (ascending return, then ticker).
* The engine's forced first decision is not a month-end; the rules are
  applied unchanged there. Orders trade at the next session's close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

START_LAG = 480   # sessions ago at the start of the formation period
SKIP = 21         # sessions ago at the end of the formation period
DECILE = 0.10
MIN_STOCKS = 10
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = START_LAG + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < START_LAG + 1:
            return {}
        window = prices.iloc[-(START_LAG + 1):]
        complete = window.columns[window.notna().all()]
        start = window[complete].iloc[0]
        end = window[complete].iloc[-(SKIP + 1)]
        valid = start > 0
        ret = (end[valid] / start[valid] - 1.0)
        ret = ret[ret.notna() & ret.apply(math.isfinite)]

        count = len(ret)
        n = max(MIN_STOCKS, int(math.floor(DECILE * count)))
        if count < 2 * n:
            return {}

        ranked = pd.DataFrame({"ticker": ret.index.astype(str), "ret": ret.to_numpy()})
        ranked = ranked.sort_values(["ret", "ticker"], kind="mergesort")
        losers = list(ranked["ticker"].iloc[:n])
        winners = list(ranked["ticker"].iloc[-n:])

        out: dict[str, float] = {t: LEG_WEIGHT / n for t in losers}
        for t in winners:
            out[t] = -LEG_WEIGHT / n
        return out
