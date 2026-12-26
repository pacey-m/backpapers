"""GARCH volatility timing on bond, commodity and currency futures.

Paper: Shen, X., Tsui, A. K. C. and Zhang, Z. (2019), "Volatility Timing in CPF
Investment Funds in Singapore: Do They Outperform Non-CPF Funds?", Risks 7(4),
106. doi:10.3390/risks7040106

The paper measures the timing skill of equity funds; the long-or-flat futures
rule below is the derivation in meta.json.

Rules (meta.json "rules"):
1. Universe: eleven futures (ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F,
   6E=F, 6J=F, 6A=F), each with a fixed sleeve of 1/11 of NAV in notional terms.
   Decisions are made every session at the close.
2. For each market separately, take the simple daily returns of the
   back-adjusted closes available up to and including the decision date (at
   most about 699 returns). Drop missing or non-finite returns. If fewer than
   550 returns remain, the market's weight is 0.
3. Subtract the mean of these returns to get residuals e(t), and let V be the
   mean of the squared residuals.
4. Fit a GARCH(1,1) with variance targeting: h(1) = V and
   h(t+1) = (1 - alpha - beta) * V + alpha * e(t)^2 + beta * h(t).
5. Choose alpha and beta by grid search, maximising the Gaussian log-likelihood
   (the sum over all residuals of -0.5 * (ln h(t) + e(t)^2 / h(t))). The grid is
   alpha in {0.02, 0.04, 0.06, 0.08, 0.10, 0.13, 0.16, 0.20} and beta in
   {0.70, 0.75, 0.80, 0.84, 0.87, 0.90, 0.92, 0.94, 0.96, 0.975}, keeping only
   pairs with alpha + beta <= 0.995. Ties go to the first pair, looping over
   alpha and then beta in ascending order. Parameters are re-estimated at every
   decision.
6. With the chosen pair, compute the volatility forecasts
   s(t+1) = sqrt(h(t+1)) for each residual t. The last one is the forecast for
   the next session.
7. Compare the latest forecast with the simple mean of the last 500 forecasts
   (the latest one included), all from the same fitted parameters.
8. If the latest forecast is at or below that mean, the market's weight is +1/11
   (long). If it is above, the weight is 0 (flat). There are no short positions.
9. Sleeves of flat markets are not redistributed, so gross exposure lies between
   0 and 100% of NAV.

Implementation notes
* lookback = 700 sessions gives at most 699 returns.
* A return is taken between consecutive rows of the window, so a missing close
  drops the returns on both sides of it.
* A market whose V is zero or not finite gets weight 0.
* The recursion runs once over time for all valid (alpha, beta) pairs together.
  A small tolerance keeps pairs with alpha + beta exactly 0.995 despite
  floating-point rounding.
* The full target weight vector is returned at every decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ALPHAS = (0.02, 0.04, 0.06, 0.08, 0.10, 0.13, 0.16, 0.20)
BETAS = (0.70, 0.75, 0.80, 0.84, 0.87, 0.90, 0.92, 0.94, 0.96, 0.975)
MAX_PERSISTENCE = 0.995
TOLERANCE = 1e-12
# Valid pairs, ordered by alpha and then beta, so argmax picks the first of any tie.
PAIRS = tuple(
    (a, b) for a in ALPHAS for b in BETAS if a + b <= MAX_PERSISTENCE + TOLERANCE
)
MIN_RETURNS = 550
FORECAST_WINDOW = 500
SLEEVE = 1.0 / 11.0


def _is_calm(closes: np.ndarray) -> bool:
    """True if the latest GARCH volatility forecast is at or below its average."""
    with np.errstate(divide="ignore", invalid="ignore"):
        returns = closes[1:] / closes[:-1] - 1.0
    returns = returns[np.isfinite(returns)]
    n = len(returns)
    if n < MIN_RETURNS:
        return False

    squared = (returns - returns.mean()) ** 2
    variance = float(squared.mean())
    if not np.isfinite(variance) or variance <= 0.0:
        return False

    alpha = np.array([a for a, _ in PAIRS])
    beta = np.array([b for _, b in PAIRS])
    omega = (1.0 - alpha - beta) * variance

    # Rows are h(1) .. h(n+1); columns are the (alpha, beta) pairs.
    h = np.empty((n + 1, len(PAIRS)))
    h[0] = variance
    for t in range(n):
        h[t + 1] = omega + alpha * squared[t] + beta * h[t]

    fitted = h[:-1]
    log_likelihood = -0.5 * (np.log(fitted) + squared[:, None] / fitted).sum(axis=0)
    best = int(np.argmax(log_likelihood))

    forecasts = np.sqrt(h[1:, best])
    return bool(forecasts[-1] <= forecasts[-FORECAST_WINDOW:].mean())


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {
            t: (SLEEVE if _is_calm(prices[t].to_numpy(dtype=float)) else 0.0)
            for t in self.universe
        }
