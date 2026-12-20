"""Momentum gap timed long-short momentum.

Paper: Huang, S. (2021), "The Momentum Gap and Return Predictability",
Review of Financial Studies. doi:10.1093/rfs/hhab093

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each month-end decision date, using their
   adjusted daily closes.
2. At each month-end, compute each stock's formation return as the cumulative
   return from the close about 252 sessions ago to the close about 21 sessions
   ago (12-1 momentum). Skip stocks with missing data.
3. Rank stocks by formation return. Winners are the top 10% and losers the
   bottom 10% (deciles).
4. Momentum gap = the equal-weighted mean formation return of winners minus the
   equal-weighted mean formation return of losers, at this month-end.
5. Build the history of the gap: recompute the gap at each previous month-end
   for as long as the data window allows (members and prices at each past date,
   using the stocks available in the current window). Require at least 12 past
   values.
6. Signal: invest only if the current gap is below the 80th percentile of the
   past gap values, using an expanding window that excludes the current value
   and is capped at the most recent 60 monthly values. Otherwise hold cash
   (all weights 0).
7. When invested, weights are +1/N_w on each winner and -1/N_l on each loser,
   so gross exposure is 2 (long 100%, short 100%).
8. Rebalance monthly. Weights are held until the next month-end decision. The
   expected time out of the market is about 20% of months.

Implementation notes
* Formation return at row i = close[i - 21] / close[i - 252] - 1. A stock is
  skipped when either close is missing or not positive.
* The SP500 price history allows a lookback of about 500 sessions. With a
  strict 252-session start only 11 past month-ends fit in the window, so rule 5
  could never be met. Ambiguity resolved via "about 252 sessions": when the
  window is shorter than 252 sessions before row i - 21's formation start, the
  start is the window's first close, provided it is at least 240 sessions back.
  This affects only the oldest past gap. The current gap always uses the full
  252 sessions. This normally gives 12 past values.
* Past month-ends are the last row of each calendar month in the window,
  excluding the month of the decision date. Past gaps use the stocks that are
  columns of the current window (current members), as rule 5 says.
* If fewer than 12 past gaps exist anyway, momentum is traded without the filter
  (assumption from the extraction notes).
* 80th percentile = linear-interpolated quantile (numpy default). Invest only
  if the current gap is strictly below it.
* Decile size = floor(10% of valid stocks), at least 1. Ties are broken by
  ticker (stable sort on ticker-sorted data).
* Weights are scaled by (1 - 1e-9) so float rounding cannot push gross
  exposure above 2.0.
* The engine's forced first decision is not a month-end: the latest close
  stands in for the month-end close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORM = 252          # formation start: sessions before the decision row
SKIP = 21           # formation end: sessions before the decision row
MIN_FORM = 240      # shortest acceptable formation start ("about 252")
DECILE = 0.10
PCT = 0.80
MIN_PAST = 12
MAX_PAST = 60
SAFETY = 1.0 - 1e-9


def _formation(values: np.ndarray, tickers: pd.Index, i: int) -> pd.Series | None:
    """Formation returns of all stocks with data, at row i (None if too short)."""
    start = max(i - FORM, 0)
    if i - start < MIN_FORM or i - SKIP < 0:
        return None
    base = values[start]
    end = values[i - SKIP]
    ok = np.isfinite(base) & np.isfinite(end) & (base > 0) & (end > 0)
    ret = np.full(base.shape, np.nan)
    ret[ok] = end[ok] / base[ok] - 1.0
    s = pd.Series(ret, index=tickers).dropna()
    return s.sort_index()


def _deciles(ret: pd.Series) -> tuple[list[str], list[str]] | None:
    k = int(len(ret) * DECILE)
    if k < 1:
        return None
    ordered = ret.sort_values(kind="mergesort")
    losers = list(ordered.index[:k])
    winners = list(ordered.index[-k:])
    return winners, losers


def _gap(ret: pd.Series) -> tuple[float, list[str], list[str]] | None:
    groups = _deciles(ret)
    if groups is None:
        return None
    winners, losers = groups
    gap = float(ret[winners].mean()) - float(ret[losers].mean())
    return gap, winners, losers


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        values = prices.to_numpy(dtype=float)
        tickers = prices.columns
        n = len(prices)

        current = _formation(values, tickers, n - 1)
        if current is None:
            return {}
        now = _gap(current)
        if now is None:
            return {}
        gap, winners, losers = now

        # Past month-end rows (last row of each earlier calendar month).
        periods = prices.index.to_period("M")
        month_last = pd.Series(np.arange(n), index=periods).groupby(level=0).last()
        past_rows = month_last.to_numpy()[:-1]

        history: list[float] = []
        for i in past_rows:
            ret = _formation(values, tickers, int(i))
            if ret is None:
                continue
            g = _gap(ret)
            if g is not None and np.isfinite(g[0]):
                history.append(g[0])
        history = history[-MAX_PAST:]

        if len(history) >= MIN_PAST:
            threshold = float(np.quantile(np.array(history), PCT))
            if not gap < threshold:
                return {}

        w_long = SAFETY / len(winners)
        w_short = SAFETY / len(losers)
        out: dict[str, float] = {t: float(w_long) for t in winners}
        for t in losers:
            out[t] = float(-w_short)
        return out
