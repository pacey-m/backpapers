"""Commodity futures SSA forecast, top-1 long.

Paper: Kosch, R. and Forsberg, R. (2026), "Seasonal Trading in Commodity Futures:
Evidence from Regression and Singular Spectrum Signals". arXiv:2609.12227.
https://arxiv.org/abs/2609.12227

Rules (meta.json "rules"):
1. On the last session of each month, consider the 15 commodity futures: cocoa,
   coffee, WTI crude oil, copper, cotton, gold, lean hogs, heating oil, live
   cattle, natural gas, sugar, silver, corn, soybeans and wheat.
2. For each market and calendar month, the monthly simple return runs from the
   open of the month's first session to the close of the month's last session,
   on the same back-adjusted series. The monthly log return is
   ln(last close / first open). If the first session has no valid open, use the
   close of the session before it instead (our choice).
3. The estimation window is the latest N = 120 of these monthly log returns,
   including the month just ended. Raw returns are used, with no volatility
   normalisation and no demeaning. A market without a complete window is not
   ranked (our choice).
4. For each market, build the L x K trajectory (Hankel) matrix of the window with
   L = 36 and K = N - L + 1 = 85, take its singular value decomposition, keep the
   12 components with the largest singular values, and turn the rank-12 matrix
   back into a series of 120 values by averaging along the anti-diagonals.
5. Forecast the next month's log return with the standard recurrent SSA formula.
   Let u_i be the 12 retained left singular vectors, p_i the last element of u_i,
   and v2 the sum of p_i squared. The coefficient vector R is the sum of p_i times
   the first 35 elements of u_i, divided by (1 - v2). The forecast is the dot
   product of R with the last 35 values of the reconstructed series. A forecast
   that is not finite (including v2 equal to 1) makes the market ineligible.
6. Put 100% of NAV (notional) long in the eligible market with the highest
   forecast, and zero in all other markets.
7. Hold that position until the next month-end, then re-forecast all markets and
   reset the position to 100% of NAV. The strategy is always invested: it holds
   the top-ranked market even if its forecast is negative, with no threshold,
   sign filter or stop.

Implementation notes
* An open or close is valid if it is finite and positive. A month's closing price
  is its last valid close. An invalid first-session open is replaced by the last
  valid close before that session; with neither, the month's return is missing.
* lookback = 2540 sessions is more than 120 calendar months, so the latest 120
  months in the window are never cut off at the start.
* v2 >= 1 - 1e-12 counts as v2 equal to 1. Exact ties go to the market listed
  first in the universe. If no market is eligible, all weights are zero.
* The engine's one forced initial decision is not a month-end; there the month to
  date stands in for the latest month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_MONTHS = 120
EMBEDDING = 36
COMPONENTS = 12
VERTICALITY_LIMIT = 1.0 - 1e-12
WEIGHT = 1.0

LAGGED = WINDOW_MONTHS - EMBEDDING + 1
# HANKEL[i, j] = i + j: the position in the window of each trajectory matrix entry.
HANKEL = np.add.outer(np.arange(EMBEDDING), np.arange(LAGGED))


def monthly_log_returns(close: pd.DataFrame, opens: pd.DataFrame) -> np.ndarray:
    """ln(last close / first open) per calendar month (rows) and market (columns)."""
    valid_close = close.where((close > 0.0) & (close < np.inf))
    valid_open = opens.where((opens > 0.0) & (opens < np.inf))
    start_price = valid_open.fillna(valid_close.ffill().shift(1))
    months = close.index.to_period("M")
    first_open = start_price.loc[~months.duplicated()]
    last_close = valid_close.groupby(months).last()
    return np.log(last_close.to_numpy(dtype=float) / first_open.to_numpy(dtype=float))


def ssa_forecast(series: np.ndarray) -> float:
    """One-step recurrent SSA forecast; NaN if it cannot be formed."""
    trajectory = series[HANKEL]
    u, s, vt = np.linalg.svd(trajectory, full_matrices=False)
    basis = u[:, :COMPONENTS]
    low_rank = (basis * s[:COMPONENTS]) @ vt[:COMPONENTS]
    positions = HANKEL.ravel()
    recon = np.bincount(positions, weights=low_rank.ravel()) / np.bincount(positions)
    last = basis[-1]
    v2 = float(last @ last)
    if not v2 < VERTICALITY_LIMIT:
        return float("nan")
    coefficients = (basis[:-1] @ last) / (1.0 - v2)
    return float(coefficients @ recon[-(EMBEDDING - 1):])


class Strategy(BaseStrategy):
    universe = [
        "CJ=F", "KT=F", "CL=F", "HG=F", "TT=F", "GC=F", "HE=F", "HO=F",
        "LE=F", "NG=F", "YO=F", "SI=F", "ZC=F", "ZS=F", "ZW=F",
    ]
    rebalance = "M"
    lookback = 2540
    fields = ["open"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = monthly_log_returns(prices[self.universe], ctx.bars["open"][self.universe])
        best: str | None = None
        best_forecast = -np.inf
        if len(returns) >= WINDOW_MONTHS:
            window = returns[-WINDOW_MONTHS:]
            for column, ticker in enumerate(self.universe):
                series = window[:, column]
                if not np.isfinite(series).all():
                    continue
                forecast = ssa_forecast(series)
                if np.isfinite(forecast) and forecast > best_forecast:
                    best, best_forecast = ticker, forecast
        return {t: (WEIGHT if t == best else 0.0) for t in self.universe}
