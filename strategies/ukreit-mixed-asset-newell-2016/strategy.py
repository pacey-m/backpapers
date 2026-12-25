"""UK REITs in a mean-variance mixed-asset portfolio.

Paper: Newell, G. R. and Marzuki, M. J. (2016), "The significance and performance
of UK-REITs in a mixed-asset portfolio", Journal of European Real Estate
Research. doi:10.1108/jerer-08-2015-0032

Rules (meta.json "rules"):
1. Instruments: ISF.L (UK equities), IUKP.L (UK REITs and listed property) and
   IGLT.L (UK gilts), all long-only.
2. Rebalance at the last session of each month.
3. Take each ETF's month-end adjusted close (the last available close in each
   calendar month, including the current decision date) and compute the last 30
   simple monthly returns, which needs 31 month-end closes.
4. From these 30 returns, compute each ETF's mean monthly return and the sample
   covariance matrix (divisor 29).
5. Evaluate every long-only portfolio with weights in steps of 1% that sum to
   100%. For each, compute the Sharpe ratio as portfolio mean monthly return
   divided by portfolio monthly standard deviation, with a zero risk-free rate.
6. Hold the portfolio with the highest Sharpe ratio until the next month-end.
7. If no portfolio has a positive mean return, hold 100% cash (all weights
   zero), which earns nothing.
8. If fewer than 31 month-end closes are available for any of the three ETFs,
   hold cash.

Implementation notes
* Missing daily closes (London and NYSE holidays differ) are forward-filled
  before the month-end closes are taken.
* Data cleaning for pence/pound unit glitches in London series: a daily price
  ratio near 100 or 0.01 (between 50 and 200, or between 1/200 and 1/50) is
  treated as a change of units and removed before returns are computed.
* The grid is ordered by ISF.L weight, then IUKP.L weight, both ascending; IGLT.L
  takes the remainder. Ties go to the first portfolio in this order.
* Portfolios with zero variance are skipped.
* The engine's forced first decision is not a month-end; there the latest close
  stands in for the current month-end close.
* lookback = 660 sessions covers the 30 full months plus the earlier month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ISF.L", "IUKP.L", "IGLT.L"]
RETURN_MONTHS = 30
STEPS = 100  # weights in steps of 1%
MIN_VARIANCE = 1e-16
UNIT_FACTOR = 100.0

GRID = np.array(
    [(i, j, STEPS - i - j) for i in range(STEPS + 1) for j in range(STEPS + 1 - i)],
    dtype=float,
) / STEPS


def fix_units(closes: pd.DataFrame) -> pd.DataFrame:
    """Remove roughly 100-fold jumps caused by pence/pound quoting errors."""
    ratio = closes / closes.shift(1)
    up = (ratio > 50.0) & (ratio < 200.0)
    down = (ratio > 1.0 / 200.0) & (ratio < 1.0 / 50.0)
    step = np.where(up, UNIT_FACTOR, np.where(down, 1.0 / UNIT_FACTOR, 1.0))
    return closes / np.cumprod(step, axis=0)


class Strategy(BaseStrategy):
    universe = ["ISF.L", "IUKP.L", "IGLT.L"]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in TICKERS}

        closes = fix_units(prices[TICKERS].ffill())
        month_end = closes.groupby(closes.index.to_period("M")).last()
        recent = month_end.iloc[-(RETURN_MONTHS + 1):]
        if int(recent.count().min()) < RETURN_MONTHS + 1:
            return cash

        returns = (recent / recent.shift(1) - 1.0).iloc[1:]
        mean = returns.mean().to_numpy()
        cov = returns.cov().to_numpy()

        port_mean = GRID @ mean
        port_var = np.einsum("ij,jk,ik->i", GRID, cov, GRID)
        usable = port_var > MIN_VARIANCE
        if not bool((usable & (port_mean > 0.0)).any()):
            return cash

        sharpe = np.full(len(GRID), -np.inf)
        sharpe[usable] = port_mean[usable] / np.sqrt(port_var[usable])
        best = GRID[int(np.argmax(sharpe))]
        return {t: float(w) for t, w in zip(TICKERS, best)}
