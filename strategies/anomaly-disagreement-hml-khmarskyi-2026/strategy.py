"""Anomaly-signal disagreement long-short (price-based proxy).

Paper: Khmarskyi, V. (2026), "3D Portfolio Optimization: Jointly Optimizing
Return, Risk, and Disagreement", SSRN Working Paper. doi:10.2139/ssrn.7687901

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, take the S&P 500 members as of
   that date that have at least 253 sessions of non-missing adjusted closes
   ending on that date.
2. Daily returns are simple close-to-close returns of adjusted closes. SPY
   daily returns are the market series. Sessions are trading days ending on
   the decision date.
3. Compute seven characteristics per stock. (1) MOM: return from the close 252
   sessions ago to the close 21 sessions ago. (2) HIGH52: today's close divided
   by the maximum close of the last 252 sessions. (3) STREV: return over the
   last 21 sessions. (4) VOL: standard deviation of the last 252 daily returns.
   (5) BETA: OLS slope of the stock's last 252 daily returns on SPY's returns
   over the same days. (6) IVOL: standard deviation of the residuals of an OLS
   regression of the last 63 daily stock returns on SPY's returns (with
   intercept). (7) MAX: the largest daily return of the last 21 sessions.
4. Directions: MOM +1, HIGH52 +1, STREV -1, VOL -1, BETA -1, IVOL -1, MAX -1.
5. Directional signal: cross-sectional percentile rank p in (0,1] among the
   eligible stocks (average ranks for ties, rank / count);
   s = direction * (2p - 1).
6. Theme weights: 1/6 each for MOM and HIGH52, 1/3 for STREV, 1/12 each for
   VOL, BETA, IVOL and MAX.
7. Disagreement D = sqrt(sum(w_k * (s_k - m)^2)), with m = sum(w_k * s_k).
8. Sort eligible stocks into quintiles by D. Long the top quintile in equal
   weights summing to +1.0, short the bottom quintile in equal weights summing
   to -1.0.
9. SPY weight is always 0. All other stocks have weight 0. Hold until the next
   month-end rebalance.

Implementation notes
* The window is the last 253 rows (252 returns). A stock is eligible only if
  all 253 closes are present; SPY covers the same dates. Stocks with any
  missing or non-finite characteristic are dropped before ranking.
* "21 sessions ago" is row -22 and "252 sessions ago" is row -253; HIGH52 uses
  the maximum of the last 252 closes (today's included).
* Standard deviations use pandas' default ddof=1; IVOL residual std uses
  ddof=1 too. Every stock uses the same sample size, so ddof does not change
  the ranks.
* Quintiles: long D >= 80th percentile, short D <= 20th percentile of D
  (pandas quantile, linear interpolation). With fewer than 50 eligible stocks,
  or if the two groups overlap (degenerate D), all weights are 0.
* The forced first decision is not a month-end; it is treated the same way.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 253          # closes needed (252 returns)
YEAR = 252
MONTH = 21
IVOL_DAYS = 63
MIN_STOCKS = 50
TOP_Q = 0.8
BOTTOM_Q = 0.2

DIRECTIONS = pd.Series(
    {"MOM": 1.0, "HIGH52": 1.0, "STREV": -1.0, "VOL": -1.0,
     "BETA": -1.0, "IVOL": -1.0, "MAX": -1.0}
)
THEME_WEIGHTS = pd.Series(
    {"MOM": 1 / 6, "HIGH52": 1 / 6, "STREV": 1 / 3, "VOL": 1 / 12,
     "BETA": 1 / 12, "IVOL": 1 / 12, "MAX": 1 / 12}
)


def _slope_and_resid(r: pd.DataFrame, m: pd.Series) -> tuple[pd.Series, pd.DataFrame]:
    """OLS with intercept of each column of r on m: slopes and residuals."""
    mc = m - m.mean()
    rc = r - r.mean()
    beta = rc.mul(mc, axis=0).sum() / float((mc ** 2).sum())
    resid = rc - np.outer(mc.to_numpy(), beta.to_numpy())
    return beta, resid


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {MARKET: 0.0}
        if MARKET not in prices.columns or len(prices) < WINDOW:
            return out
        window = prices.iloc[-WINDOW:]
        if window[MARKET].isna().any():
            return out
        stocks = [c for c in window.columns if c != MARKET and window[c].notna().all()]
        if len(stocks) < MIN_STOCKS:
            return out

        px = window[stocks]
        rets = (px / px.shift(1) - 1.0).iloc[1:]
        mkt = (window[MARKET] / window[MARKET].shift(1) - 1.0).iloc[1:]

        beta, _ = _slope_and_resid(rets, mkt)
        _, resid63 = _slope_and_resid(rets.iloc[-IVOL_DAYS:], mkt.iloc[-IVOL_DAYS:])

        chars = pd.DataFrame({
            "MOM": px.iloc[-(MONTH + 1)] / px.iloc[-WINDOW] - 1.0,
            "HIGH52": px.iloc[-1] / px.iloc[-YEAR:].max(),
            "STREV": px.iloc[-1] / px.iloc[-(MONTH + 1)] - 1.0,
            "VOL": rets.std(),
            "BETA": beta,
            "IVOL": resid63.std(),
            "MAX": rets.iloc[-MONTH:].max(),
        })
        chars = chars.replace([np.inf, -np.inf], np.nan).dropna()
        n = len(chars)
        if n < MIN_STOCKS:
            return out

        pct = chars.rank(method="average") / n
        signals = (2.0 * pct - 1.0) * DIRECTIONS
        w = THEME_WEIGHTS[signals.columns]
        mean = signals.mul(w, axis=1).sum(axis=1)
        disp = np.sqrt((signals.sub(mean, axis=0) ** 2).mul(w, axis=1).sum(axis=1))

        longs = disp.index[disp >= disp.quantile(TOP_Q)]
        shorts = disp.index[disp <= disp.quantile(BOTTOM_Q)]
        if len(longs) == 0 or len(shorts) == 0 or len(longs.intersection(shorts)) > 0:
            return out

        for t in longs:
            out[str(t)] = 1.0 / len(longs)
        for t in shorts:
            out[str(t)] = -1.0 / len(shorts)
        return out
