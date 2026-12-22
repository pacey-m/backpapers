"""Timing momentum: moving-average filter on the winners-minus-losers portfolio.

Paper: Lin, C., Yang, N.-T., Chou, R. K. and Ko, K.-C. (2021), "A timing
momentum strategy", Accounting and Finance. doi:10.1111/acfi.12825

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Decide on
   the last session of each month.
2. Momentum score for a stock at date t: total return from t-252 sessions to
   t-21 sessions (12-1 month). Stocks missing prices over that window are
   excluded.
3. Past WML series (computed inside the function from the available history):
   for each of the previous 6 month-ends s (s = t-1 month ... t-6 months, using
   month-end sessions), rank the currently available stocks by the momentum
   score at s, form an equal-weighted portfolio of the top 10% (winners) and the
   bottom 10% (losers), and compute the winners-minus-losers return over the
   following month (to the next month-end). Chain these returns into a
   cumulative index, with 7 month-end points including the current one.
4. Timing signal: ON if the latest cumulative WML index value is above the
   simple average of its last 6 month-end values (a 6-month moving average);
   otherwise OFF.
5. If ON: rank current stocks by the momentum score at t; weight +0.5 spread
   equally across the top decile and -0.5 spread equally across the bottom
   decile (gross 1.0, dollar neutral).
6. If OFF: all weights are 0 (cash, no interest).
7. Weights are held until the next month-end decision.

Implementation notes
* Month-end sessions are the last session of each calendar month in the window;
  the decision date t is the latest point (the forced first decision, which is
  not a month-end, uses its own close as the current point).
* "Currently available stocks" are today's columns of ``prices``. A stock's
  score at a date i is valid only if it has prices on every session from i-252
  to i-21 (and a positive price at i-252).
* For a past month-end s, only stocks with a valid score at s and valid prices
  at s and at the next month-end enter the ranking (extraction notes).
* Decile size = max(1, floor(10% of valid stocks)). Fewer than 50 valid stocks,
  or too little history for 7 month-end points, means cash. Ties are broken by
  ticker name.
* The WML index starts at 1.0 at the 6th-previous month-end; the signal compares
  its current value with the mean of its last 6 values (current one included).
* lookback = 420 sessions: the 6th-previous month-end sits at most ~132
  sessions before t and needs 252 sessions of history behind it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 252
SKIP = 21
MA_MONTHS = 6
DECILE = 0.10
MIN_STOCKS = 50
LEG = 0.5


def _scores(values: np.ndarray, i: int, cols: pd.Index) -> pd.Series:
    """12-1 momentum at row i; NaN where the window is incomplete."""
    window = values[i - FORMATION: i - SKIP + 1]
    start = values[i - FORMATION]
    valid = ~np.isnan(window).any(axis=0) & (start > 0)
    safe_start = np.where(valid, start, 1.0)
    score = np.where(valid, values[i - SKIP] / safe_start - 1.0, np.nan)
    return pd.Series(score, index=cols)


def _deciles(score: pd.Series) -> tuple[list[str], list[str]]:
    score = score.dropna()
    n = max(1, int(len(score) * DECILE))
    df = pd.DataFrame({"s": score.to_numpy(), "t": [str(c) for c in score.index]},
                      index=score.index)
    winners = df.sort_values(["s", "t"], ascending=[False, True]).index[:n]
    losers = df.sort_values(["s", "t"], ascending=[True, True]).index[:n]
    return list(winners), list(losers)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 420

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cols = prices.columns
        values = prices.to_numpy(dtype=float)
        positions = pd.Series(np.arange(len(prices)), index=prices.index)
        me_pos = positions.groupby(prices.index.to_period("M")).last().to_numpy()
        if len(me_pos) < MA_MONTHS + 1:
            return {}
        points = me_pos[-(MA_MONTHS + 1):]
        if points[0] - FORMATION < 0:
            return {}

        # Past WML returns over the 6 months, chained into a cumulative index.
        index_values = [1.0]
        for k in range(MA_MONTHS):
            i, j = int(points[k]), int(points[k + 1])
            p0, p1 = values[i], values[j]
            hold_ok = ~np.isnan(p0) & ~np.isnan(p1) & (p0 > 0)
            hold = pd.Series(np.where(hold_ok, p1 / np.where(hold_ok, p0, 1.0) - 1.0, np.nan),
                             index=cols)
            score = _scores(values, i, cols).where(hold.notna())
            if int(score.notna().sum()) < MIN_STOCKS:
                return {}
            winners, losers = _deciles(score)
            wml = float(hold[winners].mean()) - float(hold[losers].mean())
            index_values.append(index_values[-1] * (1.0 + wml))

        cum = np.array(index_values)
        if not cum[-1] > cum[-MA_MONTHS:].mean():
            return {}

        # ON: long top decile, short bottom decile at t.
        score_t = _scores(values, len(prices) - 1, cols)
        if int(score_t.notna().sum()) < MIN_STOCKS:
            return {}
        winners, losers = _deciles(score_t)
        out: dict[str, float] = {}
        for t in winners:
            out[str(t)] = LEG / len(winners)
        for t in losers:
            out[str(t)] = -LEG / len(losers)
        return out
