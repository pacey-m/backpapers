"""Two-factor pair trading on a four-coin crypto basket.

Paper: Figa-Talamanca, G., Focardi, S. M. and Patacca, M. (2021), "Common dynamic
factors for cryptocurrencies and multiple pair-trading statistical arbitrages",
Decisions in Economics and Finance 44, 863-882. doi:10.1007/s10203-021-00318-x

Rules (meta.json "rules"):
1. Every UTC day, after the daily close, take the last 1096 daily closes (about
   three years) of BTC-USD, ETH-USD, LTC-USD and XMR-USD, including that day. No
   trade is made until all four have a full window. The window moves forward one
   day at a time.
2. Subtract from each coin's price level its mean over the window. Get starting
   values by principal components: the loadings b_i1 and b_i2 are the unit-length
   eigenvectors of the two largest eigenvalues of the 4x4 covariance matrix of
   the demeaned prices. Sign the first so that BTC's loading is positive and the
   second so that ETH's loading is positive. The starting factors are the sums
   over coins of b_ik times the demeaned price, and the starting errors e_i are
   the demeaned prices minus the two factor parts.
3. Estimate the factors from a state-space model (this plug-in estimate, in place
   of the authors' Bayesian one, is our choice). The demeaned price of coin i is
   b_i1 f1 + b_i2 f2 + e_i, with no other noise. Each factor and each error
   follows its own independent AR(1) without a constant (AR(1) errors are our
   choice). The AR coefficients and innovation variances come from the starting
   factors and errors, and the loadings stay at their principal-component values.
   Run a Kalman filter and then a smoother over the window; the smoothed f1 and
   f2 are the factors used below.
4. For each smoothed factor, estimate an AR(1) coefficient lambda_k without a
   constant over the window. The one-day-ahead forecast of each factor is
   lambda_k times its latest value. The forecast demeaned price of coin i is
   b_i1 times the first forecast plus b_i2 times the second; the forecast price
   adds back the coin's window mean. Errors are not forecast.
5. Trade only if both conditions hold. The correlation between the two smoothed
   factors over the window is below 0.18 in absolute value. The second factor is
   stationary: a Dickey-Fuller regression of its daily change on its lagged level
   (no constant, no extra lags) gives a t-statistic below -1.94, the 5% critical
   value (test form and level are our choice). Otherwise hold no positions and
   stay in cash.
6. Rank the four coins by their forecast demeaned price divided by b_i1, highest
   first. The top two form the first leg (s_i = +1) and the bottom two the second
   leg (s_i = -1).
7. Define the spread value on any day as the sum over coins of s_i times price
   divided by b_i1, that is, holding 1/b_i1 units of each coin. Let v be its
   value at today's prices, g its value at tomorrow's forecast prices, and sigma
   the standard deviation of its daily values over the window (the window as
   history is our choice), using today's legs and loadings.
8. With c = 0.20: if g > v + c*sigma, buy the spread (long the top two coins,
   short the bottom two). If g < v - c*sigma, sell the spread (short the top two,
   long the bottom two). Otherwise there is no trade for this day and all weights
   are zero.
9. When there is a trade, set each coin's weight to its signed dollar value in
   the spread (direction times s_i times price divided by b_i1), divided by the
   sum of the four absolute dollar values, so that gross exposure is 100% of NAV
   (gross exposure level is our choice).
10. Each position lasts one day: it is closed at the following day's rebalance
    and replaced only by that day's own signal. Nothing is carried over from
    earlier days, so a day without a signal is spent in cash.

Implementation notes
* Isolated one-day price gaps are forward-filled. If fewer than 1096 complete
  rows remain, the strategy is in cash.
* Prices are not standardised. Variances and standard deviations are sample
  ones (ddof=1); AR innovation variances are mean squared residuals.
* State (f1, f2, e1..e4), observation H = [B, I], no observation noise. The
  initial mean (zero) and covariance (diagonal, window variances of the starting
  factors and errors) are the prior for the first observation. The smoother is
  Rauch-Tung-Striebel. Parameters are constant within a window, so the gains are
  held fixed once the predicted covariance has converged.
* A negative b_i1 for a non-BTC coin is kept as the formula gives it. If any
  |b_i1| < 1e-8, the strategy is in cash. Ranking ties follow universe order.
* Every decision returns a weight for all four coins (never "no change").
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 1096
BTC = 0
ETH = 1
MAX_CORR = 0.18
DF_CRITICAL = -1.94
THRESHOLD = 0.20
MIN_LOADING = 1e-8
GAIN_TOL = 1e-10


def _ar1(x: np.ndarray) -> np.ndarray:
    """No-constant AR(1) coefficient of each column of ``x``."""
    return (x[1:] * x[:-1]).sum(axis=0) / (x[:-1] ** 2).sum(axis=0)


def _smooth(y: np.ndarray, h: np.ndarray, phi: np.ndarray, q: np.ndarray, p0: np.ndarray) -> np.ndarray:
    """Kalman filter and RTS smoother with diagonal transition and no observation noise."""
    rows, states = len(y), len(phi)
    predicted = np.zeros((rows, states))
    filtered = np.zeros((rows, states))
    smoother_gains: list[np.ndarray] = []
    p_pred = p0
    converged = False
    for t in range(rows):
        if t > 0:
            predicted[t] = phi * filtered[t - 1]
        if not converged:
            hp = h @ p_pred
            gain = np.linalg.solve(hp @ h.T, hp).T
            p_filt = p_pred - gain @ hp
            p_filt = 0.5 * (p_filt + p_filt.T)
            p_next = np.outer(phi, phi) * p_filt + q
            smoother_gains.append(np.linalg.solve(p_next, phi[:, None] * p_filt).T)
            sd = np.sqrt(np.diag(p_next))
            converged = bool(np.all(np.abs(p_next - p_pred) <= GAIN_TOL * np.outer(sd, sd)))
            p_pred = p_next
        filtered[t] = predicted[t] + gain @ (y[t] - h @ predicted[t])

    smoothed = filtered.copy()
    last_gain = len(smoother_gains) - 1
    for t in range(rows - 2, -1, -1):
        smoothed[t] = filtered[t] + smoother_gains[min(t, last_gain)] @ (smoothed[t + 1] - predicted[t + 1])
    return smoothed


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD", "XMR-USD"]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {ticker: 0.0 for ticker in self.universe}
        window = prices[self.universe].ffill(limit=1).dropna()
        if len(window) < WINDOW:
            return cash
        levels = window.to_numpy(dtype=float)[-WINDOW:]
        mean = levels.mean(axis=0)
        demeaned = levels - mean

        # Principal-component starting values (eigh sorts eigenvalues ascending).
        _, vectors = np.linalg.eigh(np.cov(demeaned, rowvar=False))
        first = vectors[:, -1]
        second = vectors[:, -2]
        if first[BTC] < 0.0:
            first = -first
        if second[ETH] < 0.0:
            second = -second
        loadings = np.column_stack([first, second])
        if np.any(np.abs(first) < MIN_LOADING):
            return cash
        start_factors = demeaned @ loadings
        start_errors = demeaned - start_factors @ loadings.T

        # Plug-in state-space model, then filter and smoother.
        start = np.column_stack([start_factors, start_errors])
        phi = _ar1(start)
        innovation_var = ((start[1:] - phi * start[:-1]) ** 2).mean(axis=0)
        if not np.all(innovation_var > 0.0):
            return cash
        h = np.column_stack([loadings, np.eye(len(self.universe))])
        states = _smooth(demeaned, h, phi, np.diag(innovation_var), np.diag(start.var(axis=0, ddof=1)))
        factors = states[:, :2]

        # Trading conditions: factor correlation and stationarity of the second factor.
        correlation = float(np.corrcoef(factors[:, 0], factors[:, 1])[0, 1])
        lagged = factors[:-1, 1]
        change = np.diff(factors[:, 1])
        sum_sq = float(lagged @ lagged)
        rho = float(lagged @ change) / sum_sq
        residuals = change - rho * lagged
        std_error = np.sqrt(float(residuals @ residuals) / (len(change) - 1) / sum_sq)
        t_stat = rho / std_error
        if not (abs(correlation) < MAX_CORR and t_stat < DF_CRITICAL):
            return cash

        # One-day-ahead forecast and ranking.
        forecast_demeaned = loadings @ (_ar1(factors) * factors[-1])
        order = np.argsort(-(forecast_demeaned / first), kind="stable")
        legs = np.full(len(self.universe), -1.0)
        legs[order[:2]] = 1.0

        # Threshold test on the spread.
        units = legs / first
        spread = levels @ units
        value = float(spread[-1])
        forecast_value = float((forecast_demeaned + mean) @ units)
        band = THRESHOLD * float(spread.std(ddof=1))
        if forecast_value > value + band:
            direction = 1.0
        elif forecast_value < value - band:
            direction = -1.0
        else:
            return cash

        dollars = direction * units * levels[-1]
        gross = float(np.abs(dollars).sum())
        if not (np.isfinite(gross) and gross > 0.0):
            return cash
        return {ticker: float(dollars[i] / gross) for i, ticker in enumerate(self.universe)}
