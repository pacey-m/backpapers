"""Tactical value-momentum-cash rotation with weighted least squares forecasts.

Paper: Hsieh, H.-H., Hodnett, K. and Van Rensburg, P. (2012), "Application Of
Tactical Style Allocation For Global Equity Portfolios", International Business
& Economics Research Journal 11. doi:10.19030/iber.v11i7.7061

Rules (meta.json "rules"):
1. At each month-end, take the month-end adjusted closes (last close of each
   calendar month, the decision date being the latest one) of VLUE, IVLU, MTUM
   and IMTM, and compute simple monthly returns for each.
2. Build two style return series: value = 0.5 x VLUE return + 0.5 x IVLU
   return; momentum = 0.5 x MTUM return + 0.5 x IMTM return. Use only months in
   which all four ETFs have a return.
3. For each style separately, define the predictor x(t) as the compounded style
   return over the three months ending at month t, and the target y(t) as the
   style return in month t+1.
4. Fit y = a + b x by weighted least squares on the most recent 24 (x, y) pairs
   whose target month has already ended (use all available pairs if fewer than
   24, but at least 18; otherwise hold cash). The weights rise linearly with
   recency: 1 for the oldest pair up to n for the newest, where n is the number
   of pairs.
5. Forecast next month's return of each style as a + b times the current x (the
   three months ending at the decision month). If x has zero weighted variance,
   use b = 0 and a = the weighted mean of y.
6. Estimate the 2x2 sample covariance matrix S of the two style monthly returns
   over the last 24 months (all available months if fewer).
7. Choose style weights w = (value, momentum) on a grid with step 0.01, with
   both weights at least 0 and their sum at most 1, maximising
   w'f - (4/2) w'Sw, where f holds the two forecasts and cash is assumed to
   return zero.
8. Split each style weight equally between its two ETFs. The rest, 1 minus the
   sum of the style weights, stays in cash. No short positions or leverage.
9. Rebalance monthly. The portfolio is fully in cash when both forecasts are
   zero or negative, and partly in cash when the positive forecasts are small
   relative to risk. We do not know in advance how often this happens.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close stands for the decision month, which is treated as
  ended. This also applies to the engine's one forced initial decision, which is
  not a month-end.
* A month with a missing return for any ETF is dropped, so IVLU's partial first
  month is never used.
* The grid is built from integers (hundredths). On ties the smallest total
  invested weight wins, then the smaller value weight.
* 24 pairs need 28 month-end closes; lookback = 600 sessions covers them.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VALUE_ETFS = ["VLUE", "IVLU"]
MOMENTUM_ETFS = ["MTUM", "IMTM"]
SIGNAL_MONTHS = 3
MAX_PAIRS = 24
MIN_PAIRS = 18
COV_MONTHS = 24
RISK_AVERSION = 4.0
GRID_STEPS = 100  # step of 0.01


def _forecast(returns: np.ndarray) -> float:
    """Weighted least squares forecast of next month's style return."""
    gross = 1.0 + returns
    # x[k] is the compounded return over the three months ending at month k + 2.
    x = gross[2:] * gross[1:-1] * gross[:-2] - 1.0
    x_fit = x[:-1][-MAX_PAIRS:]
    y_fit = returns[SIGNAL_MONTHS:][-MAX_PAIRS:]
    w = np.arange(1, len(x_fit) + 1, dtype=float)
    x_mean = float(np.sum(w * x_fit) / np.sum(w))
    y_mean = float(np.sum(w * y_fit) / np.sum(w))
    sxx = float(np.sum(w * (x_fit - x_mean) ** 2))
    slope = 0.0
    if sxx > 1e-16:
        slope = float(np.sum(w * (x_fit - x_mean) * (y_fit - y_mean))) / sxx
    intercept = y_mean - slope * x_mean
    return intercept + slope * float(x[-1])


def _optimise(f: np.ndarray, cov: np.ndarray) -> tuple[float, float]:
    """Long-only mean-variance weights (value, momentum) on the grid."""
    steps = np.arange(GRID_STEPS + 1)
    i, j = np.meshgrid(steps, steps, indexing="ij")
    feasible = (i + j) <= GRID_STEPS
    i, j = i[feasible], j[feasible]
    v = i / GRID_STEPS
    m = j / GRID_STEPS
    variance = cov[0, 0] * v ** 2 + 2.0 * cov[0, 1] * v * m + cov[1, 1] * m ** 2
    utility = v * f[0] + m * f[1] - RISK_AVERSION / 2.0 * variance
    # Last key is primary: highest utility, then least invested, then least value.
    best = np.lexsort((i, i + j, -utility))[0]
    return float(v[best]), float(m[best])


class Strategy(BaseStrategy):
    universe = ["VLUE", "IVLU", "MTUM", "IMTM"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        monthly = (month_end / month_end.shift(1) - 1.0).dropna()
        if len(monthly) - SIGNAL_MONTHS < MIN_PAIRS:
            return cash

        value = (0.5 * monthly[VALUE_ETFS[0]] + 0.5 * monthly[VALUE_ETFS[1]]).to_numpy()
        momentum = (
            0.5 * monthly[MOMENTUM_ETFS[0]] + 0.5 * monthly[MOMENTUM_ETFS[1]]
        ).to_numpy()

        f = np.array([_forecast(value), _forecast(momentum)])
        cov = np.cov(np.vstack([value[-COV_MONTHS:], momentum[-COV_MONTHS:]]))
        w_value, w_momentum = _optimise(f, cov)

        target = {t: w_value / 2.0 for t in VALUE_ETFS}
        target.update({t: w_momentum / 2.0 for t in MOMENTUM_ETFS})
        return target
