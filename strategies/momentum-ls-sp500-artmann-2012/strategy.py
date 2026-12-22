"""Cross-sectional momentum long-short in S&P 500 stocks (12-1 month, deciles).

Paper: Artmann, S., Finter, P. and Kempf, A. (2012), "Determinants of Expected
Stock Returns: Large Sample Evidence from the German Market", Journal of
Business Finance & Accounting. doi:10.1111/j.1468-5957.2012.02286.x
(Adapted: the paper uses German stocks; this test uses S&P 500 members.)

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point in time).
2. At each month-end, compute each stock's momentum as the close at the end of
   the previous month (about 21 sessions ago) divided by the close about 252
   sessions ago, minus 1. This skips the most recent month.
3. Drop stocks that lack the full price history needed for the lookback.
4. Rank the remaining stocks by momentum. Go long the top 10% (decile) with
   equal weights summing to +0.5, and short the bottom 10% with equal weights
   summing to -0.5. Gross exposure is 1.0 and net exposure is 0.
5. Rebalance monthly at the last session of the month and hold until the next
   rebalance.

Implementation notes
* Following the extraction notes, prices are sampled at month-end sessions: the
  last session of each calendar month in the window. The decision date's month
  is the last group; the "end of the previous month" close is the last session
  of the month before, and the close "12 months before" is the last session of
  the month twelve months before the decision date's month. At the engine's
  forced first decision (not a month-end) the same rows are used.
* A stock is dropped when either of those two closes is NaN (it listed too
  recently) or the older close is not positive.
* Decile size is floor(N / 10) of the valid stocks. If fewer than 50 stocks are
  valid (from the extraction notes; never binding for the S&P 500 in practice),
  no positions are held.
* Ties are broken deterministically by ticker (stable sort on ticker-sorted data).
* lookback = 300 sessions (about 14 months) always contains the month-end
  session 12 months before the decision date's month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS_BACK = 12
DECILE = 0.10
SIDE_WEIGHT = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        dates = prices.index.to_series()
        month_end_dates = dates.groupby(prices.index.to_period("M")).max()
        if len(month_end_dates) < MONTHS_BACK + 1:
            return {}
        monthly = prices.loc[month_end_dates.values]

        recent = monthly.iloc[-2]                  # previous month-end close
        past = monthly.iloc[-(MONTHS_BACK + 1)]    # month-end close 12 months earlier
        valid = recent.notna() & past.notna() & (past > 0)
        mom = (recent[valid] / past[valid] - 1.0).sort_index()
        mom = mom[mom.notna()]

        n = len(mom)
        k = int(n * DECILE)
        if n < MIN_STOCKS or k < 1:
            return {}

        ranked = mom.sort_values(kind="mergesort")  # ascending, ties by ticker
        losers = ranked.index[:k]
        winners = ranked.index[-k:]

        w = SIDE_WEIGHT / k
        out: dict[str, float] = {str(t): float(w) for t in winners}
        for t in losers:
            out[str(t)] = float(-w)
        return out
