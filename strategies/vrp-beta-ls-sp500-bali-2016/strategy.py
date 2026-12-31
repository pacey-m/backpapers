"""Long-short S&P 500 stocks on their covariance with the variance risk premium.

Paper: Bali, T. G. and Zhou, H. (2017), "Risk, Uncertainty, and Expected
Returns", Journal of Financial and Quantitative Analysis 52(2), 707-742.
doi:10.1017/s0022109016000417

Rules (meta.json "rules"):
1. At the last session of each month t, take the S&P 500 members on that date
   that have at least 252 daily returns in the available price window. Every
   estimate uses only data in that window, up to and including t.
2. For every session s, IV_s = (^VIX close on s)^2 / 12, in percent squared.
3. For every session s, RV_s is the sum of the last 21 squared daily log returns
   of ^GSPC, each multiplied by 100.
4. Fit by OLS RV_(s+21) = alpha + beta * IV_s + gamma * RV_s, using every
   session s in the window with s+21 <= t.
5. VRP_s = IV_s - (alpha + beta * IV_s + gamma * RV_s), using the coefficients
   fitted at t.
6. Fit an AR(1) with intercept by least squares to the daily VRP series and,
   separately, to each eligible stock's daily simple returns. Keep the residuals.
7. Fit a GARCH(1,1) to each residual series: next variance = b0 + b1 * squared
   residual + b2 * current variance, by Gaussian maximum likelihood with
   variance targeting and a parameter grid. Divide each residual by its
   conditional standard deviation.
8. For each stock, fit a mean-reverting DCC with the VRP series:
   q_(s+1) = rbar + a1 * (u_i,s * u_v,s - rbar) + a2 * (q_s - rbar), with rbar
   the sample correlation of the standardized residuals. The diagonal terms
   follow the same recursion with target 1, and a1, a2 maximize the bivariate
   correlation likelihood. The forecast covariance for the next period is
   q_iv / sqrt(q_ii * q_vv) times the GARCH standard deviation forecasts of the
   stock and of the VRP.
9. Rank the eligible stocks by this forecast covariance, keeping its sign. Long
   the top 10% and short the bottom 10%, equally weighted, +100% of NAV long and
   -100% short. Hold until the next month-end. ^VIX and ^GSPC have weight 0.

Implementation notes
* lookback = 500 sessions, about the longest window the stock data allows.
* An isolated missing ^VIX close is forward-filled (one session).
* A stock is eligible if it has a price at t and at least 252 returns in the
  whole window. Its AR, GARCH and DCC models are then estimated on the sessions
  it shares with the VRP series.
* A session with a missing residual is left out of the likelihood and the GARCH
  and DCC states are not updated on it.
* GARCH: b0 = s2 * (1 - b1 - b2), with s2 the sample variance of the residuals,
  and the recursion starts at s2. DCC: q_iv starts at rbar, q_ii and q_vv at 1,
  and |r| is clipped at 0.999 in the likelihood. Grid ties go to the first point.
* The last recursion step, using the residuals at t, gives the t+1 forecast.
* Each side holds floor(N / 10) stocks; ranking ties are broken by ticker. If
  the VRP regression cannot be fitted or fewer than 50 stocks are eligible,
  nothing is held. ^VIX and ^GSPC are left out of the weights (so they get 0).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
SPX = "^GSPC"
RV_WINDOW = 21
HORIZON = 21
MIN_RETURNS = 252
MIN_STOCKS = 50
DECILE = 10
R_MAX = 0.999
MAX_PERSISTENCE = 0.999

GARCH_GRID = np.array(
    [
        (b1, b2)
        for b1 in (0.02, 0.04, 0.06, 0.09, 0.12, 0.18, 0.25)
        for b2 in (0.50, 0.65, 0.75, 0.82, 0.87, 0.90, 0.93, 0.96)
        if b1 + b2 < MAX_PERSISTENCE
    ]
)
DCC_GRID = np.array(
    [
        (a1, a2)
        for a1 in (0.0, 0.005, 0.01, 0.02, 0.035, 0.06, 0.10)
        for a2 in (0.0, 0.5, 0.8, 0.9, 0.94, 0.97, 0.99)
        if a1 + a2 < MAX_PERSISTENCE
    ]
)


def _variance_risk_premium(prices: pd.DataFrame) -> np.ndarray | None:
    """Daily VRP over the window (NaN where undefined), or None if it cannot be fitted."""
    iv = prices[VIX].ffill(limit=1) ** 2 / 12.0
    market = 100.0 * np.log(prices[SPX] / prices[SPX].shift(1))
    rv = (market ** 2).rolling(RV_WINDOW).sum()
    future_rv = rv.shift(-HORIZON)

    fit = (iv.notna() & rv.notna() & future_rv.notna()).to_numpy()
    n_obs = int(fit.sum())
    if n_obs <= 3:
        return None
    x = np.column_stack(
        [np.ones(n_obs), iv.to_numpy(dtype=float)[fit], rv.to_numpy(dtype=float)[fit]]
    )
    y = future_rv.to_numpy(dtype=float)[fit]
    coef, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank < 3:
        return None
    expected_rv = coef[0] + coef[1] * iv + coef[2] * rv
    return (iv - expected_rv).to_numpy(dtype=float)


def _ar1_residuals(series: np.ndarray) -> np.ndarray:
    """AR(1)-with-intercept residuals of each column of a (sessions, series) array."""
    lag, cur = series[:-1], series[1:]
    ok = np.isfinite(lag) & np.isfinite(cur)
    n = np.maximum(ok.sum(axis=0), 1)
    mean_lag = np.where(ok, lag, 0.0).sum(axis=0) / n
    mean_cur = np.where(ok, cur, 0.0).sum(axis=0) / n
    dx = np.where(ok, lag - mean_lag, 0.0)
    dy = np.where(ok, cur - mean_cur, 0.0)
    sxx = (dx ** 2).sum(axis=0)
    phi = (dx * dy).sum(axis=0) / np.where(sxx > 0.0, sxx, 1.0)
    alpha = mean_cur - phi * mean_lag
    return np.where(ok, cur - alpha - phi * lag, np.nan)


def _garch(resid: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Standardized residuals and next-session variance of each column."""
    ok = np.isfinite(resid)
    e = np.where(ok, resid, 0.0)
    e2 = e ** 2
    n = ok.sum(axis=0)
    mean = e.sum(axis=0) / np.maximum(n, 1)
    s2 = (np.where(ok, e - mean, 0.0) ** 2).sum(axis=0) / np.maximum(n - 1, 1)
    s2 = np.where(s2 > 0.0, s2, np.nan)

    # Likelihood of every grid point for every series.
    b1 = GARCH_GRID[:, 0][:, None]
    b2 = GARCH_GRID[:, 1][:, None]
    b0 = s2 * (1.0 - b1 - b2)
    h = np.tile(s2, (len(GARCH_GRID), 1))
    loss = np.zeros_like(h)
    for s in range(len(resid)):
        loss += np.where(ok[s], np.log(h) + e2[s] / h, 0.0)
        h = np.where(ok[s], b0 + b1 * e2[s] + b2 * h, h)
    best = np.argmin(loss, axis=0)

    # Variance path at each series' chosen parameters.
    c1 = GARCH_GRID[best, 0]
    c2 = GARCH_GRID[best, 1]
    c0 = s2 * (1.0 - c1 - c2)
    var = s2.copy()
    path = np.empty_like(resid)
    for s in range(len(resid)):
        path[s] = var
        var = np.where(ok[s], c0 + c1 * e2[s] + c2 * var, var)
    return resid / np.sqrt(path), var


def _dcc_correlation(u_stock: np.ndarray, u_vrp: np.ndarray) -> np.ndarray:
    """Next-session DCC correlation of each stock column with the VRP."""
    ok = np.isfinite(u_stock) & np.isfinite(u_vrp)[:, None]
    x = np.where(ok, u_stock, 0.0)
    y = np.where(ok, u_vrp[:, None], 0.0)
    n = np.maximum(ok.sum(axis=0), 1)
    dx = np.where(ok, x - x.sum(axis=0) / n, 0.0)
    dy = np.where(ok, y - y.sum(axis=0) / n, 0.0)
    scale = np.sqrt((dx ** 2).sum(axis=0) * (dy ** 2).sum(axis=0))
    rbar = (dx * dy).sum(axis=0) / np.where(scale > 0.0, scale, 1.0)

    a1 = DCC_GRID[:, 0][:, None]
    a2 = DCC_GRID[:, 1][:, None]
    q_iv = np.tile(rbar, (len(DCC_GRID), 1))
    q_ii = np.ones_like(q_iv)
    q_vv = np.ones_like(q_iv)
    loss = np.zeros_like(q_iv)
    for s in range(len(x)):
        r = np.clip(q_iv / np.sqrt(q_ii * q_vv), -R_MAX, R_MAX)
        one_minus = 1.0 - r ** 2
        squares = x[s] ** 2 + y[s] ** 2
        term = np.log(one_minus) + (squares - 2.0 * r * x[s] * y[s]) / one_minus - squares
        loss += np.where(ok[s], term, 0.0)
        q_iv = np.where(ok[s], rbar + a1 * (x[s] * y[s] - rbar) + a2 * (q_iv - rbar), q_iv)
        q_ii = np.where(ok[s], 1.0 + a1 * (x[s] ** 2 - 1.0) + a2 * (q_ii - 1.0), q_ii)
        q_vv = np.where(ok[s], 1.0 + a1 * (y[s] ** 2 - 1.0) + a2 * (q_vv - 1.0), q_vv)

    best = np.argmin(loss, axis=0)
    cols = np.arange(x.shape[1])
    return q_iv[best, cols] / np.sqrt(q_ii[best, cols] * q_vv[best, cols])


class Strategy(BaseStrategy):
    universe = ["SP500", "^VIX", "^GSPC"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if VIX not in prices.columns or SPX not in prices.columns:
            return {}
        stocks = prices.drop(columns=[VIX, SPX])
        returns = stocks / stocks.shift(1) - 1.0
        eligible = stocks.iloc[-1].notna() & (returns.notna().sum() >= MIN_RETURNS)
        names = sorted(eligible.index[eligible.to_numpy()])
        if len(names) < MIN_STOCKS:
            return {}

        vrp = _variance_risk_premium(prices)
        if vrp is None or not np.isfinite(vrp).any():
            return {}
        first = int(np.argmax(np.isfinite(vrp)))

        vrp_resid = _ar1_residuals(vrp[first:][:, None])
        stock_resid = _ar1_residuals(returns[names].to_numpy(dtype=float)[first:])

        u_vrp, h_vrp = _garch(vrp_resid)
        u_stock, h_stock = _garch(stock_resid)
        corr = _dcc_correlation(u_stock, u_vrp[:, 0])
        covariance = corr * np.sqrt(h_stock) * np.sqrt(h_vrp[0])

        forecast = pd.Series(covariance, index=names)
        forecast = forecast[np.isfinite(forecast.to_numpy())]
        if len(forecast) < MIN_STOCKS:
            return {}

        # names are in ticker order, so a stable sort breaks ties by ticker.
        ranked = forecast.sort_values(ascending=False, kind="stable")
        size = len(ranked) // DECILE
        target = {ticker: 1.0 / size for ticker in ranked.index[:size]}
        target.update({ticker: -1.0 / size for ticker in ranked.index[-size:]})
        return target
