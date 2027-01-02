"""Walk-forward maximum-Sharpe portfolio of SPY, QQQ and gold.

Paper: Li, H. C. (2025), "Application of Bitcoin in Investment Strategy",
Modern Economy 16(2), 300-324. doi:10.4236/me.2025.162014

Rules (meta.json "rules"):
1. The portfolio holds only SPY, GLD and QQQ (the paper's portfolio without bitcoin).
2. New target weights are set once a year, at the last session of December, and
   apply to the whole following calendar year.
3. The estimation window is expanding: every monthly return from January 2017
   through the December just ended (12 months for the 2018 weights, 24 for 2019,
   and so on).
4. Monthly returns are the changes between consecutive month-end adjusted closes.
   The mean vector and sample covariance matrix of these returns are annualised by
   multiplying by 12.
5. The target weights are those that maximise the annualised mean return divided
   by the annualised volatility (risk-free rate of zero), with each weight at
   least 0 and the weights summing to 1.
6. At every month-end the portfolio is reset to the current year's target weights
   (our choice). It is always fully invested, with no leverage, short positions or
   cash.

Implementation notes
* No state is kept: each decision re-estimates the weights in force. The cutoff is
  the December of the decision year on December's last session, otherwise the
  December of the year before. The window therefore only changes once a year.
* The first return (January 2017) needs the December 2016 month-end close, so
  ``expanding = True`` keeps the whole history in ``prices``.
* The sample covariance uses ddof=1.
* The long-only maximum-Sharpe problem is solved exactly: for every subset of two
  or more assets the candidate is proportional to inv(cov) * mean, kept only if
  the raw weights have a positive sum and all normalised weights are positive.
  The single-asset portfolios are always candidates. The highest Sharpe wins.
* With fewer than 12 monthly returns there are no target weights, so the
  portfolio is in cash. This can only apply before the December 2017 month-end
  (for example the engine's forced first decision just before 2018).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FIRST_CLOSE_MONTH = "2016-12"  # base close for the January 2017 return
MIN_RETURNS = 12
PERIODS_PER_YEAR = 12.0


def max_sharpe_long_only(mean: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Weights (>= 0, summing to 1) with the highest mean / volatility."""
    n = len(mean)
    best_weights = np.zeros(n)
    best_sharpe = -math.inf
    for mask in range(1, 2 ** n):
        subset = [i for i in range(n) if mask >> i & 1]
        sub_mean = mean[subset]
        sub_cov = cov[np.ix_(subset, subset)]
        if len(subset) == 1:
            w = np.ones(1)
        else:
            raw = np.linalg.solve(sub_cov, sub_mean)
            total = float(raw.sum())
            if total <= 0.0:
                continue
            w = raw / total
            if not (w > 0.0).all():
                continue
        variance = float(w @ sub_cov @ w)
        if variance <= 0.0:
            continue
        sharpe = float(w @ sub_mean) / math.sqrt(variance)
        if sharpe > best_sharpe:
            best_sharpe = sharpe
            best_weights = np.zeros(n)
            best_weights[subset] = w
    return best_weights


class Strategy(BaseStrategy):
    universe = ["SPY", "GLD", "QQQ"]
    rebalance = "M"
    lookback = 260
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        new_year_set = ctx.is_month_end and ctx.date.month == 12
        cutoff_year = ctx.date.year if new_year_set else ctx.date.year - 1

        closes = prices[self.universe]
        month_end = closes.groupby(closes.index.to_period("M")).last()
        window = month_end.loc[pd.Period(FIRST_CLOSE_MONTH, freq="M"):pd.Period(f"{cutoff_year}-12", freq="M")]
        returns = window.pct_change().iloc[1:].dropna()
        if len(returns) < MIN_RETURNS:
            return {}

        values = returns.to_numpy(dtype=float)
        mean = values.mean(axis=0) * PERIODS_PER_YEAR
        cov = np.cov(values, rowvar=False, ddof=1) * PERIODS_PER_YEAR
        target = max_sharpe_long_only(mean, cov)
        return {t: float(w) for t, w in zip(self.universe, target)}
