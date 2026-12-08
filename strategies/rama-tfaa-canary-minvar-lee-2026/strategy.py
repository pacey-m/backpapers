"""Risk-Aware Momentum Allocation (TIP canary + capped minimum variance).

Paper: Lee, S. (2026), "Risk-Aware Momentum Allocation (RAMA): Combining Canary
Momentum and Minimum-Variance Portfolio Construction", SSRN Working Paper.
doi:10.2139/ssrn.7757240

Rules (meta.json "rules"):
1. Decisions are taken on the last session of each month, using adjusted daily
   closes sampled at month-ends: the current month-end close and earlier
   month-end closes.
2. Momentum score of an ETF: the average of its total returns over the last
   1, 3, 6 and 12 months, each measured from month-end close to month-end
   close: (r1 + r3 + r6 + r12) / 4.
3. Canary: compute the momentum score of TIP. TIP is a signal only and is
   never held.
4. Risk-on (TIP score > 0): rank the ten offensive ETFs (SPY, QQQ, IWM, VGK,
   EWJ, EEM, VNQ, DBC, GLD, TLT) by momentum score and select the top 6.
5. Covariance for the six selected ETFs: the sample covariance of their monthly
   simple returns over the last 32 months (33 month-end closes). Shrink it with
   a fixed intensity of 0.5 toward its own diagonal:
   Sigma = 0.5*S + 0.5*diag(S).
6. Weights: solve the long-only minimum-variance problem min w'Sigma w subject
   to sum(w) = 1 and 0 <= w_i <= 0.25. The portfolio is 100% invested in the
   six ETFs. All other ETFs get weight 0.
7. Risk-off (TIP score <= 0): compute the momentum scores of IEF and BIL and
   hold 100% in the one with the higher score. All other ETFs get weight 0.
8. Hold the weights until the next month-end decision. There is no cash beyond
   the case where BIL is chosen.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest row and counts as the current month-end
  (on the engine's forced first decision, which is not a month-end, the latest
  close stands in for it).
* lookback = 700 sessions holds at least 33 month-end closes. If fewer than 32
  monthly returns are available, all available ones are used (minimum 12);
  with fewer than 12, the six selected ETFs get equal weights of 1/6.
* The sample covariance uses the usual n-1 denominator.
* The capped minimum-variance problem is solved deterministically by projected
  gradient descent: start at 1/6 each, step 1/(2*max eigenvalue of Sigma),
  project onto {sum = 1, 0 <= w <= 0.25} by bisection on a shift tau with
  w = clip(v - tau, 0, 0.25); at most 2000 iterations, stopping when the
  weights move less than 1e-10.
* Momentum ties are broken alphabetically by ticker (also between IEF and BIL,
  so an exact tie picks BIL). A TIP score of exactly 0 is risk-off.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

OFFENSIVE = ["SPY", "QQQ", "IWM", "VGK", "EWJ", "EEM", "VNQ", "DBC", "GLD", "TLT"]
CANARY = "TIP"
DEFENSIVE = ["IEF", "BIL"]
MOM_MONTHS = [1, 3, 6, 12]
TOP_N = 6
COV_RETURNS = 32
MIN_COV_RETURNS = 12
SHRINK = 0.5
CAP = 0.25
MAX_ITER = 2000
TOL = 1e-10
BISECT_ITER = 200


def _project(v: np.ndarray) -> np.ndarray:
    """Project v onto {sum(w) = 1, 0 <= w <= CAP} by bisection on a shift tau."""
    lo, hi = float(v.min()) - CAP, float(v.max())
    for _ in range(BISECT_ITER):
        tau = 0.5 * (lo + hi)
        if np.clip(v - tau, 0.0, CAP).sum() > 1.0:
            lo = tau
        else:
            hi = tau
    return np.clip(v - 0.5 * (lo + hi), 0.0, CAP)


def _min_variance(sigma: np.ndarray) -> np.ndarray:
    n = sigma.shape[0]
    w = np.full(n, 1.0 / n)
    lam_max = float(np.linalg.eigvalsh(sigma).max())
    if not np.isfinite(lam_max) or lam_max <= 0.0:
        return w
    step = 1.0 / (2.0 * lam_max)
    for _ in range(MAX_ITER):
        w_new = _project(w - step * 2.0 * sigma @ w)
        if float(np.abs(w_new - w).max()) < TOL:
            w = w_new
            break
        w = w_new
    return w


class Strategy(BaseStrategy):
    universe = OFFENSIVE + [CANARY] + DEFENSIVE
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        last = month_end.iloc[-1]
        score = sum(last / month_end.iloc[-1 - k] - 1.0 for k in MOM_MONTHS) / len(MOM_MONTHS)

        out = {t: 0.0 for t in self.universe}
        if float(score[CANARY]) > 0.0:
            ranked = sorted(OFFENSIVE, key=lambda t: (-float(score[t]), t))
            selected = ranked[:TOP_N]
            rets = month_end[selected].iloc[-(COV_RETURNS + 1):].pct_change().iloc[1:].dropna()
            if len(rets) < MIN_COV_RETURNS:
                w = np.full(TOP_N, 1.0 / TOP_N)
            else:
                s = rets.cov().to_numpy()
                sigma = SHRINK * s + (1.0 - SHRINK) * np.diag(np.diag(s))
                w = _min_variance(sigma)
            for t, wt in zip(selected, w):
                out[t] = float(wt)
        else:
            best = sorted(DEFENSIVE, key=lambda t: (-float(score[t]), t))[0]
            out[best] = 1.0
        return out
