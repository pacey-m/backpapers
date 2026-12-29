"""Volatility-conditioned robust pairs trading on commodity futures spreads.

Paper: Binkert, B., Itkin, D., Mangers Bastian, P. and Teichmann, J. (2026),
"Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity",
Mathematical Finance. doi:10.1111/mafi.70072 (arXiv:2512.24906)

Rules (meta.json "rules"):
1. Trade four pairs, each as (first leg, second leg): (CL=F, BZ=F),
   (ZC=F, ZW=F), (ZS=F, ZM=F), (LE=F, HE=F). Each pair is computed
   independently and gets one quarter of the capital.
2. On each session, for each pair, use the last 631 sessions on which both legs
   have prices. Build each leg's cumulative log-return series from daily returns
   of the back-adjusted prices. Regress the first series on the second with an
   intercept by ordinary least squares. The slope h is the hedge ratio and the
   residual is the spread X. If h <= 0 or there is too little history, the pair
   is flat.
3. The stochastic factor is the spread's variance. Define the 630 daily spread
   changes as d_t = r1_t - h*r2_t, where r1 and r2 are the legs' daily log
   returns. Let vbar be the mean of d_t^2 over the 630 changes, and
   y = (mean of the last 21 values of d_t^2) / vbar.
4. Let s be the standard deviation of the residual over the 631 sessions,
   z = (the decision date's residual) / s, and the model's time unit
   tau = s^2 / vbar sessions. In these units the long-run mean of the factor is
   nu = 1, and the correlation between spread and factor shocks is rho = 0.
5. Split the 630 changes into 30 consecutive non-overlapping blocks of 21 ending
   on the decision date, and let each block's y_k = mean of d^2 in the block /
   vbar. Let V be the sample variance of the y_k, capped at 0.99 so that the
   Feller condition holds. Let phi be the OLS slope of y_k on y_(k-1), clipped
   to [0.05, 0.95]. Set kappa = -ln(phi) * tau / 21 and sigma^2 = 2*kappa*V.
6. theta = -sigma^2 * z^3 / (8*y^3) + (3*sigma^2 - 4*kappa) * z / (8*y^2)
   + (kappa - 1) * z / (2*y). Keep its sign as it comes out.
7. First leg w1 = 0.25 * theta / s, second leg w2 = -h * w1. A positive theta
   means long the first leg and short the second.
8. If |w1| + |w2| > 0.5, scale both legs down proportionally to 0.5, so total
   gross exposure never exceeds 2. Rebalance every session to the new weights.

Implementation notes
* Daily returns are pct_change() on the dates where both legs are present, then
  log1p. A date on which either return is <= -1 or not finite is dropped. The
  last 630 valid returns are used; the cumulative series starts at 0, which
  gives 631 points.
* lookback = 660 leaves a margin over the 631 sessions for dropped dates.
* The standard deviation s and the variance V use ddof=1. The regression of y_k
  on y_(k-1) has 29 observations and an intercept.
* If vbar, s, y or V is zero or not finite (or the regressions or the holding
  cannot be computed), the pair has zero weight. y is not floored.
* A capped pair is scaled a hair (1e-12, relative) below 0.5, so rounding cannot
  push the total gross exposure above 2.
* All eight tickers get a weight on every session.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = (("CL=F", "BZ=F"), ("ZC=F", "ZW=F"), ("ZS=F", "ZM=F"), ("LE=F", "HE=F"))
CHANGES = 630          # daily spread changes (631 points of the cumulative series)
VOL_WINDOW = 21        # changes in the current-variance estimate
BLOCKS = 30            # non-overlapping variance blocks
BLOCK_LENGTH = 21
MAX_V = 0.99
PHI_MIN = 0.05
PHI_MAX = 0.95
CAPITAL_PER_PAIR = 0.25
PAIR_GROSS_CAP = 0.5
ROUNDING_MARGIN = 1e-12


def _usable(value: float) -> bool:
    """True if ``value`` is finite and strictly positive."""
    return math.isfinite(value) and value > 0.0


def _slope(x: np.ndarray, y: np.ndarray) -> float:
    """OLS slope of y on x with an intercept (NaN if x does not vary)."""
    dx = x - x.mean()
    denom = float(np.dot(dx, dx))
    if not _usable(denom):
        return math.nan
    return float(np.dot(dx, y - y.mean())) / denom


def _pair_weights(legs: pd.DataFrame) -> tuple[float, float]:
    """Weights (first leg, second leg) for a two-column frame of prices."""
    flat = (0.0, 0.0)
    returns = legs.dropna().pct_change().to_numpy(dtype=float)
    valid = np.all(np.isfinite(returns) & (returns > -1.0), axis=1)
    logs = np.log1p(returns[valid])
    if len(logs) < CHANGES:
        return flat
    logs = logs[-CHANGES:]
    r1 = logs[:, 0]
    r2 = logs[:, 1]

    # Hedge ratio and spread from the cumulative log-return series (631 points).
    x1 = np.concatenate(([0.0], np.cumsum(r1)))
    x2 = np.concatenate(([0.0], np.cumsum(r2)))
    h = _slope(x2, x1)
    if not _usable(h):
        return flat
    residual = (x1 - x1.mean()) - h * (x2 - x2.mean())

    # Current variance factor, in units of its long-run mean.
    d2 = (r1 - h * r2) ** 2
    vbar = float(d2.mean())
    s = float(residual.std(ddof=1))
    if not (_usable(vbar) and _usable(s)):
        return flat
    y = float(d2[-VOL_WINDOW:].mean()) / vbar
    if not _usable(y):
        return flat
    z = float(residual[-1]) / s
    tau = s ** 2 / vbar

    # CIR calibration from block variances.
    blocks = d2.reshape(BLOCKS, BLOCK_LENGTH).mean(axis=1) / vbar
    v = float(blocks.var(ddof=1))
    if not _usable(v):
        return flat
    v = min(v, MAX_V)
    phi = _slope(blocks[:-1], blocks[1:])
    if not math.isfinite(phi):
        return flat
    phi = min(max(phi, PHI_MIN), PHI_MAX)
    kappa = -math.log(phi) * tau / BLOCK_LENGTH
    sigma2 = 2.0 * kappa * v

    # Robust growth-optimal holding for rho = 0 and nu = 1.
    y2 = y * y
    y3 = y2 * y
    if not _usable(y3):
        return flat
    theta = (
        -sigma2 * z ** 3 / (8.0 * y3)
        + (3.0 * sigma2 - 4.0 * kappa) * z / (8.0 * y2)
        + (kappa - 1.0) * z / (2.0 * y)
    )

    w1 = CAPITAL_PER_PAIR * theta / s
    w2 = -h * w1
    gross = abs(w1) + abs(w2)
    if not math.isfinite(gross):
        return flat
    if gross > PAIR_GROSS_CAP:
        scale = PAIR_GROSS_CAP / gross * (1.0 - ROUNDING_MARGIN)
        w1 *= scale
        w2 *= scale
    return float(w1), float(w2)


class Strategy(BaseStrategy):
    universe = ["CL=F", "BZ=F", "ZC=F", "ZW=F", "ZS=F", "ZM=F", "LE=F", "HE=F"]
    rebalance = "D"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for first, second in PAIRS:
            target[first], target[second] = _pair_weights(prices[[first, second]])
        return target
