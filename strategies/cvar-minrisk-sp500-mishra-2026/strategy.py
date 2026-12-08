"""Minimum-CVaR long-only portfolio of S&P 500 stocks.

Paper: Mishra, B. K., Onyema, E. M., Chawla, J. S., Fida, H., Chand, H. V.,
Idowu, K. O. and Okafor, C. F. (2026), "Domain-adversarial conditional
autoencoders for cross-market factor pricing and CVaR tail-risk allocation:
an exploratory study of the NIFTY-50 and S&P 500", The International Journal
of Networked and Distributed Computing. doi:10.1007/s44227-026-00140-0

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, take the S&P 500 members of that
   date that have a valid adjusted close on every one of the last 251 sessions
   (250 daily returns). Drop all other members for that month.
2. Scenarios: build the matrix R of simple daily returns over the last 250
   sessions, one row per day and one column per eligible stock. Each row is one
   equally weighted scenario.
3. Optimisation: choose weights w to minimise the 95% CVaR of the daily
   portfolio loss L_t = -R_t.w, using the Rockafellar-Uryasev form
   F(w, a) = a + (1/(0.05*250)) * sum_t max(L_t - a, 0).
4. Constraints: w_i >= 0, sum of w_i = 1 (fully invested), and w_i <= 0.05 for
   every stock.
5. Solver (deterministic): start from equal weights over the eligible stocks.
6. At each iteration, set a to the empirical 95% VaR of L under the current w:
   the 13th largest loss, where 13 = ceil(0.05*250).
7. Compute the subgradient g = -(1/(0.05*250)) * sum over days with L_t > a of R_t.
8. Take the step w <- w - eta_k * g / ||g||_2 with eta_k = 0.05 / sqrt(k+1),
   then project w onto the capped simplex {0 <= w_i <= 0.05, sum w_i = 1}.
   Find the projection by bisection on the shift tau in
   w_i = clip(v_i - tau, 0, 0.05).
9. Run 500 iterations and keep the iterate with the lowest CVaR seen.
10. Before returning the weights, set any weight below 1e-4 to zero and
    renormalise the rest to sum to 1.
11. Hold the resulting weights until the next month-end. No leverage, no
    shorts, no cash, except that the first decision without enough history
    returns zero weights.

Implementation notes
* Returns come from pct_change on the 251 trailing closes; a stock is eligible
  only if all 251 closes are present and positive and all 250 returns are
  finite. Columns are sorted by ticker so the result does not depend on the
  column order.
* The CVaR of each iterate is the mean of the 13 largest losses (equal to the
  Rockafellar-Uryasev value at the optimal a up to the fractional 12.5 term).
  The equal-weight start counts as an iterate; ties keep the earlier one.
* If ||g|| is zero the solver stops early.
* Projection: bisection on tau over [min(v) - 0.05, max(v)] for 60 steps; the
  small residual in the sum is removed by the final renormalisation (rule 10).
* If fewer than 20 stocks are eligible the 5% cap is infeasible, so the
  strategy holds nothing (returns zero weights); this should not occur after
  warm-up. Fewer than 251 rows of history also returns zero weights.
* The engine's forced first decision is not a month-end; it is treated like
  any other decision date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250            # daily returns per optimisation
ALPHA = 0.05            # tail probability (95% CVaR)
CAP = 0.05              # maximum weight per stock
ITERATIONS = 500
BASE_STEP = 0.05
BISECTION_STEPS = 60
MIN_WEIGHT = 1e-4


def _project_capped_simplex(v: np.ndarray) -> np.ndarray:
    """Project v onto {0 <= w_i <= CAP, sum w_i = 1} by bisection on tau."""
    lo = float(v.min()) - CAP
    hi = float(v.max())
    for _ in range(BISECTION_STEPS):
        mid = 0.5 * (lo + hi)
        if float(np.clip(v - mid, 0.0, CAP).sum()) > 1.0:
            lo = mid
        else:
            hi = mid
    tau = 0.5 * (lo + hi)
    return np.clip(v - tau, 0.0, CAP)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        window = window.reindex(columns=sorted(window.columns))
        closes = window.to_numpy(dtype=float)
        valid = np.isfinite(closes).all(axis=0) & (closes > 0.0).all(axis=0)
        closes = closes[:, valid]
        tickers = [t for t, ok in zip(window.columns, valid) if ok]

        returns = closes[1:] / closes[:-1] - 1.0
        finite = np.isfinite(returns).all(axis=0)
        returns = returns[:, finite]
        tickers = [t for t, ok in zip(tickers, finite) if ok]

        n = len(tickers)
        if n * CAP < 1.0 - 1e-12:
            return {}

        k_tail = math.ceil(ALPHA * WINDOW)          # 13
        scale = 1.0 / (ALPHA * WINDOW)

        w = np.full(n, 1.0 / n)
        losses = -returns @ w
        best_cvar = float(np.sort(losses)[-k_tail:].mean())
        best_w = w.copy()

        for k in range(ITERATIONS):
            var = float(np.sort(losses)[-k_tail])
            tail = losses > var
            g = -scale * returns[tail].sum(axis=0)
            norm = float(np.linalg.norm(g))
            if norm == 0.0:
                break
            eta = BASE_STEP / math.sqrt(k + 1)
            w = _project_capped_simplex(w - eta * g / norm)
            losses = -returns @ w
            cvar = float(np.sort(losses)[-k_tail:].mean())
            if cvar < best_cvar:
                best_cvar = cvar
                best_w = w.copy()

        final = np.where(best_w < MIN_WEIGHT, 0.0, best_w)
        total = float(final.sum())
        if total <= 0.0 or not math.isfinite(total):
            return {}
        final = final / total
        return {t: float(x) for t, x in zip(tickers, final) if x > 0.0}
