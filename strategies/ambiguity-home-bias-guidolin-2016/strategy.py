"""Ambiguity-averse international allocation with a CAPM prior.

Paper: Guidolin, M. and Liu, H. (2016), "Ambiguity Aversion and
Underdiversification", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109016000466

Rules (meta.json "rules"):
1. On the last session of each month, take the month-end adjusted closes of SPY,
   EWC, EWJ, EWU, EWG, EWQ and EWI and form the latest T = 30 monthly simple
   returns (31 month-end closes, including the current one).
2. Compute each monthly excess return by subtracting the risk-free return for
   that month: the ^IRX close at the previous month-end, divided by 100 and then
   by 12.
3. For SPY's excess returns, compute the sample mean m_us and the sample
   variance s2 (divisor T-1).
4. For each of the six foreign ETFs, regress its excess returns on SPY's excess
   returns with an intercept (ordinary least squares), giving alpha_i, beta_i and
   residuals. Compute the 6x6 residual covariance matrix S (divisor T-2).
5. Apply a CAPM prior worth T0 = 30 months of data, centred on zero alpha:
   posterior alpha a_i = alpha_i * T / (T + T0), which is half the estimated
   alpha.
6. Set risk aversion gamma = 5 and ambiguity aversion theta = 100. Uncertainty
   about the US mean is s2 / T, and uncertainty about the foreign alphas is
   S / (T + T0).
7. Foreign weights (vector of six):
   w_f = inverse(S) * a / (gamma + theta / (T + T0)).
8. Total US-market exposure: x = m_us / ((gamma + theta / T) * s2). The SPY
   weight is x minus the sum over the foreign ETFs of beta_i * w_i.
9. Weights may be positive or negative. If the sum of the absolute values of all
   seven weights exceeds 1, scale all of them proportionally so that it equals 1.
   Otherwise use them as they are.
10. The rest of the capital stays in cash. ^IRX is never traded (weight 0). Hold
    the weights until the next month-end.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. The decision date's close is the current month-end close. (The engine's
  one forced initial decision is not a month-end; there the latest close stands
  in for it.)
* ^IRX is forward-filled where missing and is not floored.
* If there are fewer than 31 month-ends with complete data, or the estimates are
  degenerate (zero or non-finite SPY variance or weights), hold nothing.
* S is inverted with np.linalg.solve, falling back to the pseudo-inverse if S is
  singular.
* The SPY weight uses the unscaled foreign weights; the gross-exposure cap is
  applied afterwards to all seven weights.
* lookback = 660 sessions always reaches back over the 31 month-ends needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

US = "SPY"
FOREIGN = ["EWC", "EWJ", "EWU", "EWG", "EWQ", "EWI"]
RATE = "^IRX"
T = 30
T0 = 30
GAMMA = 5.0
THETA = 100.0
MAX_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "EWC", "EWJ", "EWU", "EWG", "EWQ", "EWI", "^IRX"]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        etfs = [US] + FOREIGN

        months = prices.index.to_period("M")
        closes = prices[etfs].groupby(months).last().iloc[-(T + 1):]
        rate = prices[RATE].ffill().groupby(months).last().iloc[-(T + 1):]
        if len(closes) < T + 1 or closes.isna().to_numpy().any():
            return flat

        # Risk-free return of each month: the yield at the previous month-end.
        risk_free = rate.shift(1).iloc[1:] / 100.0 / 12.0
        if risk_free.isna().any():
            return flat
        returns = closes.pct_change().iloc[1:]
        excess = returns.sub(risk_free, axis=0)

        us = excess[US].to_numpy(dtype=float)
        foreign = excess[FOREIGN].to_numpy(dtype=float)

        m_us = float(us.mean())
        s2 = float(us.var(ddof=1))
        if not np.isfinite(s2) or s2 <= 0.0:
            return flat

        # OLS with intercept of each foreign excess return on SPY's.
        us_dev = us - m_us
        foreign_mean = foreign.mean(axis=0)
        beta = us_dev @ (foreign - foreign_mean) / float(us_dev @ us_dev)
        alpha = foreign_mean - beta * m_us
        residuals = foreign - alpha - np.outer(us, beta)
        cov = residuals.T @ residuals / (T - 2)

        posterior_alpha = alpha * T / (T + T0)
        try:
            tilt = np.linalg.solve(cov, posterior_alpha)
        except np.linalg.LinAlgError:
            tilt = np.linalg.pinv(cov) @ posterior_alpha
        w_foreign = tilt / (GAMMA + THETA / (T + T0))

        exposure = m_us / ((GAMMA + THETA / T) * s2)
        w_us = exposure - float(beta @ w_foreign)

        raw = np.concatenate(([w_us], w_foreign))
        if not np.isfinite(raw).all():
            return flat
        gross = float(np.abs(raw).sum())
        if gross > MAX_GROSS:
            raw = raw * (MAX_GROSS / gross)

        target = {t: float(w) for t, w in zip(etfs, raw)}
        target[RATE] = 0.0
        return target
