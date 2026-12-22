"""Momentum gated by aggregate market liquidity.

Paper: Avramov, D., Cheng, S. and Hameed, A. (2016), "Time-Varying Liquidity
and Momentum Profits", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109016000764

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each month-end decision date, using adjusted
   daily closes.
2. Liquidity proxy (price-only substitute for market Amihud illiquidity): for
   each stock, take the daily returns over the last 21 sessions and compute the
   Roll spread estimator 2*sqrt(max(-cov(r_t, r_{t-1}), 0)). Average it across
   all members with complete data to get the market illiquidity measure L.
3. Compute L at the current month-end and at each of the previous 11
   month-ends, using the same current members and 21-session windows ending on
   each of those dates.
4. Liquid state: the current L is below the median of those 12 L values.
   Illiquid state: otherwise.
5. Momentum signal: for each stock, the cumulative return from 252 sessions ago
   to 21 sessions ago (12-1 months). Drop stocks with missing data.
6. In a liquid state: go long the top decile by momentum at equal weights
   summing to +1.0, and short the bottom decile at equal weights summing to -1.0.
7. In an illiquid state: hold no positions (all weights 0, cash earns nothing).
8. Rebalance at the last session of each month; orders execute at the next
   session's close. Expected to be flat roughly half the time.

Implementation notes
* Month-ends are the last session of each calendar month in the window; the
  decision date (last row) is the "current month-end" (also on the engine's
  forced first decision, which is not a month-end).
* Roll estimator: 22 closes ending on the month-end give 21 daily returns and
  20 pairs (r_t, r_{t-1}); cov is the sample covariance (ddof=1) of those
  pairs. A stock counts toward L only if all 22 closes are present and its
  returns are finite.
* If fewer than 12 L values can be computed (short history or no stock with
  complete data), hold no positions.
* Momentum = close 21 sessions ago / close 252 sessions ago - 1, i.e.
  prices.iloc[-22] / prices.iloc[-253] - 1; stocks with a NaN are dropped.
* Deciles: n = floor(N / 10) stocks per side, N = stocks with a momentum
  value. Ties are broken by ticker (stable sort on alphabetically ordered
  tickers).
* lookback = 300 sessions covers 12 month-ends plus a 22-close window before
  the earliest one, and the 253 closes for momentum.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ROLL_WINDOW = 21        # daily returns per Roll window
N_MONTHS = 12           # current month-end plus the previous 11
MOM_START = 252         # sessions ago (start of momentum window)
MOM_SKIP = 21           # sessions ago (end of momentum window)
DECILE = 10
SIDE_GROSS = 1.0


def _market_illiquidity(window: pd.DataFrame) -> float:
    """Average Roll spread across stocks with complete data in ``window`` (22 closes)."""
    complete = window.loc[:, window.notna().all(axis=0)]
    if complete.shape[1] == 0:
        return float("nan")
    vals = complete.to_numpy(dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        rets = vals[1:] / vals[:-1] - 1.0          # 21 returns
    finite = np.isfinite(rets).all(axis=0)
    rets = rets[:, finite]
    if rets.shape[1] == 0:
        return float("nan")
    x = rets[1:]                                    # r_t
    y = rets[:-1]                                   # r_{t-1}
    n = x.shape[0]                                  # 20 pairs
    cov = ((x - x.mean(axis=0)) * (y - y.mean(axis=0))).sum(axis=0) / (n - 1)
    roll = 2.0 * np.sqrt(np.maximum(-cov, 0.0))
    return float(roll.mean())


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_START + 1:
            return {}

        # Month-end row positions (last session of each calendar month).
        positions = pd.Series(np.arange(len(prices)), index=prices.index)
        month_end_pos = positions.groupby(prices.index.to_period("M")).last()
        month_end_pos = month_end_pos.iloc[-N_MONTHS:].to_numpy()
        if len(month_end_pos) < N_MONTHS:
            return {}

        levels = []
        for pos in month_end_pos:
            start = int(pos) - ROLL_WINDOW
            if start < 0:
                return {}
            value = _market_illiquidity(prices.iloc[start:int(pos) + 1])
            if not math.isfinite(value):
                return {}
            levels.append(value)

        current = levels[-1]
        if not current < float(np.median(levels)):
            return {}  # illiquid state: flat

        mom = (prices.iloc[-1 - MOM_SKIP] / prices.iloc[-1 - MOM_START] - 1.0)
        mom = mom.replace([np.inf, -np.inf], np.nan).dropna().sort_index()
        n = len(mom) // DECILE
        if n == 0:
            return {}

        top = mom.sort_values(ascending=False, kind="mergesort").index[:n]
        bottom = mom.sort_values(ascending=True, kind="mergesort").index[:n]
        w = SIDE_GROSS / n
        out: dict[str, float] = {str(t): float(w) for t in top}
        for t in bottom:
            out[str(t)] = float(-w)
        return out
