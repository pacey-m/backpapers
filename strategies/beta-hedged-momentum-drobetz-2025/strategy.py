"""Beta-hedged 12-2 momentum on S&P 500 stocks.

Paper: Drobetz, W., Hollstein, F., Otto, T. and Prokopczuk, M. (2025),
"Estimating Stock Market Betas via Machine Learning", Journal of Financial and
Quantitative Analysis 60(3), 1074-1110. doi:10.1017/s0022109024000036

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted daily closes of the
   S&P 500 members on that date and SPY, with about 400 sessions of history.
2. Momentum signal: return of each stock from 252 sessions ago to 21 sessions
   ago (12-2 month style). Drop stocks with missing prices over the window.
3. Beta estimate per stock: compute OLS_1Y = slope of daily stock returns on SPY
   daily returns over the last 252 sessions, and OLS_3M = the same over the last
   63 sessions. Raw beta = 0.7*OLS_1Y + 0.3*OLS_3M. Final beta = 0.7*raw beta +
   0.3*cross-sectional mean of raw betas (shrinkage). Require at least 200 valid
   return observations.
4. Rank stocks by momentum. Long the top decile and short the bottom decile,
   equal-weighted within each leg. The long leg has total weight +0.5 and the
   short leg -0.5.
5. Hedge: SPY weight = -(sum over stocks of weight * final beta), clipped to
   [-1, 1]. With a long-short portfolio this is usually a small long or short
   SPY position.
6. All other capital stays in cash, which earns nothing. Hold the weights until
   the next month-end. Gross exposure is about 1.0 plus the hedge.

Implementation notes
* Only the columns of ``prices`` (that day's index members) plus SPY are used.
* Momentum = close 21 sessions before t (row -22) / close 252 sessions before t
  (row -253) - 1. "Missing prices over the window" is read as any NaN in the
  last 253 rows (t included); such stocks are dropped.
* Returns are simple daily returns (p_t / p_{t-1} - 1). OLS_1Y uses the last
  252 returns, OLS_3M the last 63, each on pairwise-valid observations. A stock
  passes the observation filter with >= 200 valid 1Y returns and finite slopes.
  The shrinkage mean is taken over the stocks passing that filter.
* Decile size = floor(eligible stocks / 10). If it is below 5, or SPY has no
  usable returns, the portfolio is all cash.
* Ties in momentum are broken by ticker for determinism.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
MOM_START = 252          # sessions ago
MOM_END = 21             # sessions ago
BETA_LONG = 252
BETA_SHORT = 63
MIN_OBS = 200
W_LONG_BETA = 0.7        # raw beta = 0.7*OLS_1Y + 0.3*OLS_3M
SHRINK = 0.7             # final = 0.7*raw + 0.3*mean(raw)
MIN_DECILE = 5
LEG_WEIGHT = 0.5
HEDGE_CAP = 1.0


def _ols_slope(stock: np.ndarray, mkt: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Column-wise OLS slope of stock returns on market returns (pairwise valid)."""
    valid = ~np.isnan(stock) & ~np.isnan(mkt)[:, None]
    count = valid.sum(axis=0)
    safe = np.maximum(count, 1)
    x = np.where(valid, mkt[:, None], 0.0)
    y = np.where(valid, stock, 0.0)
    xbar = x.sum(axis=0) / safe
    ybar = y.sum(axis=0) / safe
    dx = np.where(valid, x - xbar, 0.0)
    dy = np.where(valid, y - ybar, 0.0)
    sxx = (dx * dx).sum(axis=0)
    sxy = (dx * dy).sum(axis=0)
    slope = np.where(sxx > 0, sxy / np.where(sxx > 0, sxx, 1.0), np.nan)
    return slope, count


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if HEDGE not in prices.columns or len(prices) < MOM_START + 1:
            return {}
        window = prices.iloc[-(MOM_START + 1):]
        stocks = [c for c in window.columns if c != HEDGE]
        if not stocks:
            return {}

        # Momentum (12-2), dropping stocks with any missing price in the window.
        complete = window[stocks].notna().all(axis=0)
        mom = window[stocks].iloc[-(MOM_END + 1)] / window[stocks].iloc[0] - 1.0
        mom = mom[complete & np.isfinite(mom)]

        # Betas from simple daily returns.
        rets = window / window.shift(1) - 1.0
        rets = rets.iloc[1:]
        mkt = rets[HEDGE].to_numpy(dtype=float)
        if np.isnan(mkt).sum() > len(mkt) - MIN_OBS:
            return {}
        stock_rets = rets[stocks].to_numpy(dtype=float)
        b1, n1 = _ols_slope(stock_rets[-BETA_LONG:], mkt[-BETA_LONG:])
        b3, _ = _ols_slope(stock_rets[-BETA_SHORT:], mkt[-BETA_SHORT:])
        raw = pd.Series(W_LONG_BETA * b1 + (1.0 - W_LONG_BETA) * b3, index=stocks)
        passed = (pd.Series(n1, index=stocks) >= MIN_OBS) & np.isfinite(raw)
        raw = raw[passed]
        if raw.empty:
            return {}
        beta = SHRINK * raw + (1.0 - SHRINK) * float(raw.mean())

        eligible = [t for t in mom.index if t in beta.index]
        n = len(eligible) // 10
        if n < MIN_DECILE:
            return {}

        top = sorted(eligible, key=lambda t: (-float(mom[t]), t))[:n]
        bottom = sorted(eligible, key=lambda t: (float(mom[t]), t))[:n]

        out: dict[str, float] = {}
        for t in top:
            out[t] = LEG_WEIGHT / n
        for t in bottom:
            out[t] = -LEG_WEIGHT / n

        exposure = sum(w * float(beta[t]) for t, w in out.items())
        hedge = float(min(max(-exposure, -HEDGE_CAP), HEDGE_CAP))
        out[HEDGE] = hedge if np.isfinite(hedge) else 0.0
        return {t: float(w) for t, w in out.items()}
