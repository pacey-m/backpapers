"""Cost-aware no-trade band around the optimal position (futures).

Paper: Kallsen, J. and Li, S. (2013), "Portfolio Optimization under Small
Transaction Costs: a Convex Duality Approach". arXiv:1309.3479.
doi:10.48550/arxiv.1309.3479

Rules (meta.json "rules"):
1. Each of the ten futures is treated as a separate single-asset problem and gets
   an equal one-tenth slice of capital. All steps below are done per market on
   daily simple returns r of the back-adjusted settlement prices.
2. Drift estimate on day s: b_s = 252 times the mean of the last 252 daily
   returns up to and including s.
3. Variance estimate on day s: v_s = 252 times the sample variance of the last 63
   daily returns up to and including s.
4. Frictionless target position on day s, as a multiple of the market's slice:
   pi_s = b_s / (p * v_s), with risk aversion p = 5, then clipped to the range -2
   to +2. Positive is long and negative is short.
5. Activity rate on day s: eta_s = (sum over the last 126 days u of
   (pi_u - pi_(u-1) * (1 + r_u))^2) / (sum over the same 126 days of r_u^2).
6. Half-width of the no-trade band on day s:
   delta_s = (3 * eta_s * eps / (2 * p))^(1/3), with p = 5 and an assumed
   proportional cost eps = 0.0002 (2 basis points) for every market.
7. Holding path: on the decision date t, rebuild the holding h over the last 126
   sessions ending at t. Start with h = pi on the first of these sessions. On each
   later session s, set h_s to h_(s-1) clipped to the interval
   [pi_s - delta_s, pi_s + delta_s], then clip to -2 to +2. So h is unchanged
   inside the band and moves only to the nearer edge when outside it.
8. The portfolio weight of each market (notional exposure as a fraction of NAV)
   is h_t / 10, so gross exposure is at most 2.
9. Decide daily at the close. If h_t equals h_(t-1) (within 1e-9) on the rebuilt
   path for every market, return no change. Otherwise return the weights h_t / 10
   for all ten markets. The first decision of the backtest always returns the
   weights.
10. A market without enough price history for these estimates, or with zero
    estimated variance, has weight 0. Capital needs no cash for futures, and
    unused slice exposure is left empty.

Implementation notes
* Missing prices are dropped market by market before computing returns.
* "Enough history" means a full 126-session path: 503 returns (504 closes). A
  market with less, or with an undefined estimate anywhere on the path (zero
  variance, or zero squared returns), has weight 0 and does not count as changed.
* pi is clipped before it enters the activity rate.
* The first decision is recognised by empty ctx.holdings. Whenever nothing is
  held, the weights are returned.
* eps only sets the band width; the engine charges the actual trading costs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ANNUALISE = 252.0
DRIFT_WINDOW = 252
VAR_WINDOW = 63
ETA_WINDOW = 126
PATH_SESSIONS = 126
RISK_AVERSION = 5.0
COST_EPS = 0.0002
CAP = 2.0
SLICE = 0.10
SAME_TOL = 1e-9
# First pi needs DRIFT_WINDOW returns, the first eta on the path needs ETA_WINDOW
# more, and the path adds PATH_SESSIONS - 1 further sessions.
MIN_RETURNS = DRIFT_WINDOW + ETA_WINDOW + PATH_SESSIONS - 1


def holding_path(closes: pd.Series) -> list[float] | None:
    """Rebuilt holdings h over the last PATH_SESSIONS sessions, or None."""
    returns = closes.dropna().pct_change().iloc[1:]
    if len(returns) < MIN_RETURNS:
        return None

    drift = ANNUALISE * returns.rolling(DRIFT_WINDOW).mean()
    variance = ANNUALISE * returns.rolling(VAR_WINDOW).var()
    target = drift / (RISK_AVERSION * variance.where(variance > 0.0))
    target = target.clip(lower=-CAP, upper=CAP)

    gap = target - target.shift(1) * (1.0 + returns)
    squared = (returns ** 2).rolling(ETA_WINDOW).sum()
    eta = (gap ** 2).rolling(ETA_WINDOW).sum() / squared.where(squared > 0.0)
    delta = (3.0 * eta * COST_EPS / (2.0 * RISK_AVERSION)) ** (1.0 / 3.0)

    pi = target.iloc[-PATH_SESSIONS:].to_numpy()
    band = delta.iloc[-PATH_SESSIONS:].to_numpy()
    if not (np.isfinite(pi).all() and np.isfinite(band).all()):
        return None

    h = float(pi[0])
    path = [h]
    for target_s, delta_s in zip(pi[1:], band[1:]):
        h = min(max(h, float(target_s - delta_s)), float(target_s + delta_s))
        h = min(max(h, -CAP), CAP)
        path.append(h)
    return path


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "ZN=F", "GC=F", "CL=F", "HG=F",
        "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F",
    ]
    rebalance = "D"
    lookback = 505

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target: dict[str, float] = {}
        changed = False
        for ticker in self.universe:
            path = holding_path(prices[ticker])
            if path is None:
                target[ticker] = 0.0
                continue
            target[ticker] = path[-1] * SLICE
            if abs(path[-1] - path[-2]) > SAME_TOL:
                changed = True

        if changed or not ctx.holdings:
            return target
        return None
