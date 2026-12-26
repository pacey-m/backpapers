"""Thermodynamic stock-bond allocation with stress and uncertainty temperatures.

Paper: Nayar, R. and Koneru, R. (2026), "Thermodynamics of Asset Allocation",
arXiv:2612.41262. https://arxiv.org/abs/2612.41262

Rules (meta.json "rules"):
1. Trade SPY and BSV only, long-only, with weights summing to 100%. ^VIX and
   ^TNX are signals and always have zero weight.
2. Decide at every session close. Take the daily simple returns of SPY and BSV
   over all history available on that date (an expanding window, limited by the
   engine to about 700 sessions). Require at least 60 returns, otherwise hold
   nothing.
3. Estimate annualised mean returns (daily sample mean times 252) and the
   annualised covariance matrix (daily sample covariance times 252).
4. Return temperature (stands in for financial stress):
   T_ret = max(0, (V - 20) / 8), where V is the latest ^VIX close.
5. Allocation temperature (stands in for policy uncertainty): take the daily
   changes of the ^TNX level and compute their rolling 63-session standard
   deviation. z is the latest value minus the mean of all available rolling
   values, divided by their standard deviation. T_all = max(0, z).
6. Reference volatility s_ref is the annualised volatility of the daily returns
   of a 50/50 SPY/BSV mix over the same window.
7. For each candidate SPY weight x from 0 to 1 in steps of 0.005 (BSV weight
   1 - x), form the daily return series of the fixed mix x*SPY + (1-x)*BSV over
   the window. Compute its sample skewness g and excess kurtosis k, then convert
   them to a one-month horizon: g_m = g / sqrt(21) and k_m = k / 21.
8. Free energy for each candidate: F = -w'mu + 2.5 * w'Sigma w
   + T_all * s_ref * (sum of w_i ln w_i, with 0 ln 0 = 0)
   + T_ret * s_ref * (0.8 * g_m^2 + 1.06 * k_m^2).
9. Hold the candidate with the smallest F (on a tie, the smaller SPY weight).
   When both temperatures are zero this is the ordinary long-only mean-variance
   portfolio.

Implementation notes
* lookback = 700 rows, so the window holds at most 699 returns.
* Missing ^VIX and ^TNX values are forward-filled. Rows without both a SPY and a
  BSV return are dropped.
* Standard deviations and the covariance matrix are sample estimates (ddof=1).
  Skewness is m3 / m2^1.5 and excess kurtosis m4 / m2^2 - 3, from population
  central moments.
* T_all is 0 if there are fewer than 2 rolling values or their standard
  deviation is zero.
* If ^VIX has no value at all in the window, hold nothing.
* The target weights are traded every day, with no no-trade band.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["SPY", "BSV"]
MIN_RETURNS = 60
ANNUAL_DAYS = 252
VIX_CENTRE = 20.0
VIX_SCALE = 8.0
YIELD_VOL_WINDOW = 63
RISK_COEF = 2.5
HORIZON_DAYS = 21
SKEW_COEF = 0.8
KURT_COEF = 1.06
GRID_STEPS = 200  # SPY weight from 0 to 1 in steps of 0.005


class Strategy(BaseStrategy):
    universe = ["SPY", "BSV", "^VIX", "^TNX"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[ASSETS].pct_change().dropna()
        if len(returns) < MIN_RETURNS:
            return {}

        vix = float(prices["^VIX"].ffill().iloc[-1])
        if not math.isfinite(vix):
            return {}
        t_ret = max(0.0, (vix - VIX_CENTRE) / VIX_SCALE)
        t_all = self._allocation_temperature(prices["^TNX"])

        daily = returns.to_numpy(dtype=float)
        mu = daily.mean(axis=0) * ANNUAL_DAYS
        sigma = np.cov(daily, rowvar=False, ddof=1) * ANNUAL_DAYS
        half_mix = daily @ np.array([0.5, 0.5])
        s_ref = float(half_mix.std(ddof=1)) * math.sqrt(ANNUAL_DAYS)

        spy = np.arange(GRID_STEPS + 1) / GRID_STEPS
        grid = np.column_stack([spy, 1.0 - spy])

        # Higher moments of each fixed mix's daily returns (one column per candidate).
        mixes = daily @ grid.T
        centred = mixes - mixes.mean(axis=0)
        m2 = (centred ** 2).mean(axis=0)
        m3 = (centred ** 3).mean(axis=0)
        m4 = (centred ** 4).mean(axis=0)
        valid = m2 > 0.0
        safe_m2 = np.where(valid, m2, 1.0)
        skew = np.where(valid, m3 / safe_m2 ** 1.5, 0.0)
        kurt = np.where(valid, m4 / safe_m2 ** 2 - 3.0, 0.0)
        skew_month = skew / math.sqrt(HORIZON_DAYS)
        kurt_month = kurt / HORIZON_DAYS

        mean_term = grid @ mu
        var_term = np.einsum("ij,jk,ik->i", grid, sigma, grid)
        # sum of w ln w, with 0 ln 0 = 0
        neg_entropy = (grid * np.log(np.where(grid > 0.0, grid, 1.0))).sum(axis=1)
        tail_term = SKEW_COEF * skew_month ** 2 + KURT_COEF * kurt_month ** 2

        free_energy = (
            -mean_term
            + RISK_COEF * var_term
            + t_all * s_ref * neg_entropy
            + t_ret * s_ref * tail_term
        )
        # argmin returns the first minimum, i.e. the smaller SPY weight on a tie.
        best = int(np.argmin(free_energy))
        spy_weight = float(spy[best])
        return {"SPY": spy_weight, "BSV": 1.0 - spy_weight, "^VIX": 0.0, "^TNX": 0.0}

    @staticmethod
    def _allocation_temperature(tnx: pd.Series) -> float:
        changes = tnx.ffill().diff().dropna()
        rolling = changes.rolling(YIELD_VOL_WINDOW).std().dropna()
        if len(rolling) < 2:
            return 0.0
        spread = float(rolling.std())
        if not spread > 0.0:
            return 0.0
        z = (float(rolling.iloc[-1]) - float(rolling.mean())) / spread
        return max(0.0, z)
