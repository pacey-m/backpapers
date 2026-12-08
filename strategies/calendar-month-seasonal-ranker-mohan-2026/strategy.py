"""Calendar-month seasonality stock ranker (S&P 500).

Paper: Mohan, V. S. (2026), "Do Machine Learning Rankers Rescue Calendar-Month
Seasonality? A Point-in-Time Walk-Forward Evaluation of Seasonal Stock
Selection", SSRN. doi:10.2139/ssrn.7685359

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point in time).
2. Month-end prices are each stock's adjusted close on the last session of each
   calendar month. The monthly return of month t is the month-end close of t
   divided by the month-end close of t-1, minus 1.
3. Rebalance on the last session of each month. Let m be the calendar month that
   starts after the decision date (the month to be held).
4. For each current member, compute the seasonal score as the average of its
   monthly returns in calendar month m one year earlier (the month ending 11
   month-ends before the decision date) and two years earlier (23 month-ends
   before), using whichever of these two returns is available.
5. A stock with neither return available (missing month-end prices) gets no
   score and is excluded.
6. Rank the scored stocks by seasonal score in descending order and select the
   top 10% (round down, minimum 1 stock).
7. Hold the selected stocks long in equal weight, summing to 100% of NAV, until
   the next month-end. Do not take short positions and hold no cash beyond
   rounding.

Implementation notes
* Month-end rows are the rows of the last session of each calendar month in
  the window (taken as rows, so a NaN month-end close stays NaN and is treated
  as unavailable rather than replaced by an earlier close). The decision date
  is the last row and counts as month-end 0. (The engine's one forced first
  decision is not a month-end; its date stands in for month-end 0, and m is
  still the next calendar month.)
* One-year return: month-end -12 to -11; two-year return: -24 to -23, counted
  as positions in the list of month-ends in the window. Fewer than 13
  month-ends: hold nothing. Fewer than 25: only the one-year return is used.
* lookback = 502 sessions, the most the index price history (from 2016-01-04)
  allows. 24 months span about 503-505 sessions, so the window often lacks the
  month-end 24 months back; on those dates the two-year return is unavailable
  and the score is the one-year return alone ("whichever is available").
* Non-positive or non-finite prices are treated as unavailable. The score is
  the mean of the available returns (NaN-skipping). Ties are broken by
  ticker, ascending.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TOP_FRACTION = 0.10
LAG1 = 11   # month-ends before the decision date where month m (1 year ago) ends
LAG2 = 23   # same, two years ago


def _lag_return(month_end: pd.DataFrame, lag: int) -> pd.Series | None:
    """Return of the month ending `lag` month-ends before the last row."""
    end_pos = -1 - lag
    start_pos = end_pos - 1
    if len(month_end) < -start_pos:
        return None
    ret = month_end.iloc[end_pos] / month_end.iloc[start_pos] - 1.0
    return ret.replace([np.inf, -np.inf], np.nan)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 502

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        clean = prices.where(prices > 0.0)
        dates = pd.Series(clean.index, index=clean.index)
        last_sessions = dates.groupby(clean.index.to_period("M")).max()
        month_end = clean.loc[pd.DatetimeIndex(last_sessions.to_numpy())]

        returns = [r for r in (_lag_return(month_end, LAG1), _lag_return(month_end, LAG2))
                   if r is not None]
        if not returns:
            return {}

        score = pd.concat(returns, axis=1).mean(axis=1, skipna=True).dropna()
        if score.empty:
            return {}

        ranked = pd.DataFrame({"ticker": score.index.astype(str), "score": score.to_numpy()})
        ranked = ranked.sort_values(["score", "ticker"], ascending=[False, True])
        n = max(1, int(math.floor(TOP_FRACTION * len(ranked))))
        picks = ranked["ticker"].iloc[:n].tolist()
        w = 1.0 / n
        return {t: float(w) for t in picks}
