"""Mean-variance timing of social impact stocks against government bonds.

Paper: Biasin, M., Cerqueti, R., Giacomini, E., Marinelli, N., Quaranta, A. G.
and Riccetti, L. (2019), "Macro Asset Allocation with Social Impact
Investments", Sustainability 11(11), 3140. doi:10.3390/su11113140

Rules (meta.json "rules"):
1. Equity composite E: daily return = 0.614 x ICLN + 0.182 x XLV + 0.114 x PHO
   + 0.091 x MOO daily returns, with the four weights divided by their sum so
   they total exactly 1 (fixed weights, applied to each day's returns).
2. Bond composite B: daily return = 0.60 x BNDX + 0.40 x IEF daily returns.
3. Decide on the last session of each month, using the most recent 600 daily
   simple returns of E and B up to and including that date. If fewer than 500
   are available, hold nothing.
4. Expected daily returns mu_E and mu_B are the simple averages of those
   returns.
5. For each composite, fit a Gaussian GARCH(1,1) to the demeaned returns with
   variance targeting: omega = (1 - a - b) x v, where v is the sample variance.
   Choose a from 0.02 to 0.20 in steps of 0.02 and b from 0.70 to 0.98 in steps
   of 0.02, keeping a + b <= 0.995, by maximum Gaussian log-likelihood. Start
   the variance recursion at v.
6. Forecast each composite's variance as the average over the next 22 sessions:
   with h1 the one-step-ahead GARCH variance, the k-th day forecast is
   v + (a + b)^(k-1) x (h1 - v), for k = 1 to 22.
7. The covariance between E and B is their sample correlation over the same
   returns times the two forecast volatilities.
8. With risk aversion g = 5, the equity weight is
   wE = (mu_E - mu_B + g x (var_B - cov_EB)) / (g x (var_E + var_B - 2 x cov_EB)).
   The bond weight is wB = 1 - wE.
9. Limit wE to the range -0.5 to 1.5, so that gross exposure never exceeds 2;
   then set wB = 1 - wE.
10. Each ETF's target weight is its composite's weight times its share in the
    composite. Hold these targets until the next month-end.

Implementation notes
* Returns are computed on dates where all six ETFs have prices (rows with a
  missing price are dropped first). lookback = 601 prices gives 600 returns.
* The sample variance uses ddof = 1. The GARCH recursion is
  h[t+1] = omega + a * e[t]^2 + b * h[t] with h[0] = v; h1 is the value after
  the last residual. Ties keep the first grid point (a ascending, then b).
* The grid is built from integers in units of 0.02 (a + b <= 0.995 means the
  integers sum to at most 49).
* Nothing is held if an input is not finite, a variance is not positive or the
  denominator of wE is not positive.
* Target weights are multiplied by 1 - 1e-9, only so that floating-point
  rounding cannot push gross exposure above 2 at the limits of wE.
* The engine's forced initial decision, which need not be a month-end, is
  treated like any other decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY_RAW = {"ICLN": 0.614, "XLV": 0.182, "PHO": 0.114, "MOO": 0.091}
EQUITY_SHARES = {t: w / sum(EQUITY_RAW.values()) for t, w in EQUITY_RAW.items()}
BOND_SHARES = {"BNDX": 0.60, "IEF": 0.40}

WINDOW = 600
MIN_RETURNS = 500
HORIZON = 22
RISK_AVERSION = 5.0
MIN_EQUITY = -0.5
MAX_EQUITY = 1.5
ROUNDING_GUARD = 1.0 - 1e-9

# GARCH grid in units of 0.02: a = i / 50, b = j / 50.
GRID = [(i, j) for i in range(1, 11) for j in range(35, 50) if i + j <= 49]
GRID_A = np.array([i for i, _ in GRID], dtype=float) / 50.0
GRID_B = np.array([j for _, j in GRID], dtype=float) / 50.0


def _forecast_variance(returns: np.ndarray) -> float:
    """Average GARCH(1,1) daily variance forecast over the next HORIZON sessions."""
    v = float(returns.var(ddof=1))
    if not math.isfinite(v) or v <= 0.0:
        return math.nan
    squared = (returns - returns.mean()) ** 2
    omega = (1.0 - GRID_A - GRID_B) * v
    h = np.full(GRID_A.shape, v)
    loglik = np.zeros(GRID_A.shape)
    for e2 in squared:
        loglik = loglik - 0.5 * (np.log(h) + e2 / h)
        h = omega + GRID_A * e2 + GRID_B * h
    best = int(np.argmax(loglik))
    persistence = GRID_A[best] + GRID_B[best]
    path = v + persistence ** np.arange(HORIZON) * (h[best] - v)
    return float(path.mean())


class Strategy(BaseStrategy):
    universe = ["ICLN", "XLV", "PHO", "MOO", "IEF", "BNDX"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        complete = prices[self.universe].dropna()
        returns = complete.pct_change().iloc[1:].iloc[-WINDOW:]
        if len(returns) < MIN_RETURNS:
            return flat

        equity = sum(returns[t] * w for t, w in EQUITY_SHARES.items()).to_numpy(dtype=float)
        bond = sum(returns[t] * w for t, w in BOND_SHARES.items()).to_numpy(dtype=float)

        mu_e = float(equity.mean())
        mu_b = float(bond.mean())
        var_e = _forecast_variance(equity)
        var_b = _forecast_variance(bond)
        if not (math.isfinite(var_e) and math.isfinite(var_b)):
            return flat
        if var_e <= 0.0 or var_b <= 0.0:
            return flat

        correlation = float(np.corrcoef(equity, bond)[0, 1])
        cov_eb = correlation * math.sqrt(var_e) * math.sqrt(var_b)

        numerator = mu_e - mu_b + RISK_AVERSION * (var_b - cov_eb)
        denominator = RISK_AVERSION * (var_e + var_b - 2.0 * cov_eb)
        if not (math.isfinite(numerator) and math.isfinite(denominator)):
            return flat
        if denominator <= 0.0:
            return flat

        w_equity = min(max(numerator / denominator, MIN_EQUITY), MAX_EQUITY)
        w_bond = 1.0 - w_equity

        target = {t: float(w_equity * s * ROUNDING_GUARD) for t, s in EQUITY_SHARES.items()}
        target.update({t: float(w_bond * s * ROUNDING_GUARD) for t, s in BOND_SHARES.items()})
        return target
