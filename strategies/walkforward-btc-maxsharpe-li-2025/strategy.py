"""Walk-forward maximum-Sharpe portfolio with bitcoin (via GBTC), stocks and gold.

Paper: Li, H. C. (2025), "Application of Bitcoin in Investment Strategy",
Modern Economy 16(2), 300-324. doi:10.4236/me.2025.162014

Rules (meta.json "rules"):
1. The portfolio holds four assets: GBTC (standing in for bitcoin), SPY, GLD and
   QQQ. The dollar index is left out, as the author does. Weights are long-only
   and sum to 100% of NAV, with no cap on any single asset.
2. Take the adjusted close of the last session of each month for each asset and
   compute simple monthly returns.
3. The estimation sample is every monthly return from January 2017 (the first one
   runs from the December 2016 month-end to the January 2017 month-end) up to the
   latest December month-end on or before the decision date. The window expands
   by one year each year (our choice of calendar-year periods and expanding
   window).
4. On that sample, compute each asset's mean monthly return and the sample
   covariance matrix, and find the weights that maximise the annualised Sharpe
   ratio with a zero risk-free rate: (12 x portfolio mean) / (sqrt(12) x
   portfolio standard deviation). If no asset has a positive mean return, hold
   cash (our choice).
5. The weights estimated at the end of December apply to the whole following
   calendar year. The January to November month-end decisions reuse the weights
   from the previous December, and the December month-end decision computes new
   ones including that year's returns.
6. At every month-end, reset the holdings to the current target weights; trades
   execute at the next session's close (our choice of monthly reset).

Implementation notes
* No state is kept: every decision recomputes the weights from the sample ending
  at the latest completed December, so they are the same all year.
* The sample uses all past data, so the class sets expanding = True. lookback =
  260 sessions makes sure the December 2016 month-end is there at the first
  decision.
* The long-only maximum-Sharpe problem is solved exactly: for each of the 15
  non-empty subsets of the assets, x = solve(cov, mean); a subset is feasible if
  x has no negative element (within 1e-12) and a positive sum. Among the
  feasible w = x / sum(x), the one with the highest Sharpe ratio is taken.
  Singular subsets are skipped.
* The engine's forced initial decision, two sessions before 2018, is not a
  month-end. December 2017 is not complete then, so the latest December
  month-end is December 2016, the sample is empty and the portfolio stays in
  cash. The first weights come from the December 2017 month-end (12 returns).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FIRST_RETURN_MONTH = "2017-01"
MONTHS_PER_YEAR = 12
MIN_RETURNS = 2  # needed for a sample covariance
TOLERANCE = 1e-12


def max_sharpe_weights(mean: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Long-only, fully invested maximum-Sharpe weights; zeros (cash) if no mean is positive."""
    n_assets = len(mean)
    best = np.zeros(n_assets)
    if not np.any(mean > 0.0):
        return best
    best_sharpe = -np.inf
    for mask in range(1, 2 ** n_assets):
        subset = [i for i in range(n_assets) if mask & (1 << i)]
        sub_cov = cov[np.ix_(subset, subset)]
        if np.linalg.matrix_rank(sub_cov) < len(subset):
            continue
        x = np.linalg.solve(sub_cov, mean[subset])
        if np.any(x < -TOLERANCE) or not x.sum() > 0.0:
            continue
        x = np.maximum(x, 0.0)
        w = np.zeros(n_assets)
        w[subset] = x / x.sum()
        variance = float(w @ cov @ w)
        if not variance > 0.0:
            continue
        sharpe = MONTHS_PER_YEAR * float(mean @ w) / np.sqrt(MONTHS_PER_YEAR * variance)
        if sharpe > best_sharpe:
            best, best_sharpe = w, sharpe
    return best


class Strategy(BaseStrategy):
    universe = ["GBTC", "SPY", "GLD", "QQQ"]
    rebalance = "M"
    lookback = 260
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Year of the latest December month-end on or before the decision date.
        december_done = ctx.date.month == 12 and ctx.is_month_end
        last_year = ctx.date.year if december_done else ctx.date.year - 1

        closes = prices[self.universe]
        month_end = closes.groupby(closes.index.to_period("M")).last()
        returns = month_end.pct_change()
        first = pd.Period(FIRST_RETURN_MONTH, freq="M")
        last = pd.Period(f"{last_year}-12", freq="M")
        sample = returns.loc[(returns.index >= first) & (returns.index <= last)].dropna()

        if len(sample) < MIN_RETURNS:
            return {ticker: 0.0 for ticker in self.universe}

        values = sample.to_numpy(dtype=float)
        target = max_sharpe_weights(values.mean(axis=0), np.cov(values, rowvar=False, ddof=1))
        return {ticker: float(w) for ticker, w in zip(self.universe, target)}
