"""Cross-asset futures VAR arbitrage (daily lead-lag long-short).

Paper: DeMiguel, V., Nogales, F. J. and Uppal, R. (2014), "Stock Return Serial
Dependence and Out-of-Sample Portfolio Performance", Review of Financial Studies
27(4), 1031-1073. doi:10.1093/rfs/hhu002

Rules (meta.json "rules"):
1. Markets: ES=F, ZN=F, CL=F, GC=F, ZC=F and 6E=F. The rule runs every session
   (daily rebalancing) on the back-adjusted daily closes. Only sessions on which
   all six markets have a price are used.
2. Daily return: r(i,t) = close(i,t) / close(i,t-1) - 1 for each market i.
3. Volatility scaling: sigma(i,t) is the sample standard deviation of market i's
   60 daily returns from t-60 to t-1 (the return of day t is excluded). The
   scaled return is z(i,t) = r(i,t) / sigma(i,t).
4. Estimation: on each decision date T, fit by ordinary least squares the VAR(1)
   z(t+1) = a + B z(t) + e(t+1), with a full 6x6 matrix B and an intercept in
   each equation, using the latest 500 pairs (z(t), z(t+1)) whose second day is
   no later than T.
5. Forecast: f = a + B z(T), the predicted scaled return of each market for the
   next session.
6. Demean: d(i) = f(i) minus the equal-weighted average of the six forecasts.
7. Weighting: raw(i) = d(i) / s(i), where s(i) is the sample standard deviation
   of market i's latest 60 daily returns up to and including T.
8. Scaling: divide the positive raw values by their sum so the long positions
   total +100% of NAV, and divide the negative raw values by the absolute value
   of their sum so the short positions total -100% of NAV. Gross exposure is
   200% and notional net exposure is zero.
9. If there is not enough history for 500 estimation pairs, or any volatility is
   zero or missing, or there is no positive or no negative raw value, hold no
   positions.
10. New target weights are set every session from a freshly estimated model,
    with no threshold or smoothing. Trades execute at the next session's close.

Implementation notes
* Sessions lacking any of the six closes are dropped before returns are taken,
  so a return spans from the previous complete session.
* 500 pairs need 501 scaled returns, each with 60 earlier returns: 561 returns,
  or 562 complete closes. lookback = 600 leaves room for dropped sessions.
* "Any volatility is zero or missing" covers every sigma used in the estimation
  window and every s(i). "Hold no positions" is an empty weight dict.
* Weights are shrunk by a factor of 1 - 1e-12 only so that floating-point
  rounding cannot push gross exposure above the 200% limit.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["ES=F", "ZN=F", "CL=F", "GC=F", "ZC=F", "6E=F"]
VOL_WINDOW = 60
EST_PAIRS = 500
ROUNDING_GUARD = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "ZC=F", "6E=F"]
    rebalance = "D"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[MARKETS].dropna()
        returns = closes.pct_change().iloc[1:]
        # 500 pairs need 501 z values, and each z needs 60 prior returns.
        if len(returns) < VOL_WINDOW + EST_PAIRS + 1:
            return {}

        # sigma(t) uses the returns t-60 .. t-1, hence the shift.
        sigma = returns.rolling(VOL_WINDOW).std().shift(1)
        sigma_window = sigma.iloc[-(EST_PAIRS + 1):].to_numpy(dtype=float)
        latest_vol = returns.iloc[-VOL_WINDOW:].std().to_numpy(dtype=float)
        if not (np.isfinite(sigma_window).all() and (sigma_window > 0.0).all()):
            return {}
        if not (np.isfinite(latest_vol).all() and (latest_vol > 0.0).all()):
            return {}

        z = returns.iloc[-(EST_PAIRS + 1):].to_numpy(dtype=float) / sigma_window
        if not np.isfinite(z).all():
            return {}

        # VAR(1) with intercept: all six equations share the same regressors.
        design = np.column_stack([np.ones(EST_PAIRS), z[:-1]])
        coef = np.linalg.lstsq(design, z[1:], rcond=None)[0]
        forecast = np.concatenate([[1.0], z[-1]]) @ coef

        raw = (forecast - forecast.mean()) / latest_vol
        long_sum = float(raw[raw > 0.0].sum())
        short_sum = float(-raw[raw < 0.0].sum())
        if not (long_sum > 0.0 and short_sum > 0.0):
            return {}

        target = np.where(raw > 0.0, raw / long_sum, raw / short_sum) * ROUNDING_GUARD
        return {ticker: float(weight) for ticker, weight in zip(MARKETS, target)}
