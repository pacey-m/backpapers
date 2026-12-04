"""Bitcoin context-mean reversion with an adaptive IR threshold (daily GBTC proxy).

Paper: Wołyniak, J. and Ślepaczuk, R. (2026), "From Forecast Error to Trading
Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly
Bitcoin", arXiv:2612.03609.

Rules (meta.json "rules"):
1. Universe: GBTC only. The strategy is called on every session (daily
   rebalancing).
2. Edge: on each session t, compute M_t, the simple mean of the last 21 closing
   prices including session t. The edge is e_t = M_t / P_t - 1, where P_t is the
   close on session t.
3. Threshold grid (in percent): 0.125, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5,
   7, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30. Each value tau (as a fraction)
   defines a candidate position p_s(tau): +1 if e_s > tau, -1 if e_s < -tau, and
   0 otherwise.
4. Candidate accounts: for each tau and each past decision session s, the
   candidate return is R_s(tau) = (1 - 0.0005*|p_s(tau) - p_{s-1}(tau)|)
   * (1 + p_s(tau) * r_{s+2}) - 1, with r_{s+2} = P_{s+2}/P_{s+1} - 1. The first
   candidate position in the window starts from flat (p = 0 before the first row).
5. Scoring window: at decision session t, use only rows with s <= t-2; take at
   most the 252 most recent such rows.
6. Score: ARC = exp((252/n) * sum(log(1+R_s))) - 1, ASD = sqrt(252) * sample std
   (ddof=1) of R_s, IR* = ARC / ASD.
7. Selection: cash has score 0. A band qualifies only if IR* is finite, ARC > 0
   and ASD > 0. Choose the highest IR*; on an exact tie take the larger tau. If
   no band qualifies, or fewer than 24 completed rows exist, choose cash.
8. Target weight: cash -> 0. Otherwise +1.0 if e_t > tau*, -1.0 if e_t < -tau*,
   0 if |e_t| <= tau*.
9. Return the target weight on every session. Uninvested capital is cash
   earning nothing.

Implementation notes
* NaN closes are dropped before any computation; all indices refer to the
  cleaned close series, whose last row is the decision session t.
* Candidate histories are rebuilt from flat every day over the rolling window
  (no state kept between calls).
* The "fewer than 24 completed rows" test counts usable rows s (index >= 20,
  s <= t-2), so trading can begin once 46 valid closes exist.
* A candidate whose return path contains R_s <= -1 gets a non-finite or
  non-positive ARC and is therefore ineligible.
* lookback = 300 sessions: 21 closes for the first edge, 252 scored rows and
  2 sessions of fill/return lag need 274 rows.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GBTC"
CONTEXT = 21
TAUS_PCT = [0.125, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5, 7, 10,
            12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30]
TAUS = np.array([x / 100.0 for x in TAUS_PCT])
COST = 0.0005
SCORE_ROWS = 252
MIN_ROWS = 24
ANN = 252.0


def _positions(edge: np.ndarray) -> np.ndarray:
    """Candidate positions, shape (len(edge), len(TAUS))."""
    e = edge[:, None]
    return np.where(e > TAUS[None, :], 1.0, np.where(e < -TAUS[None, :], -1.0, 0.0))


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna().to_numpy(dtype=float)
        n_obs = len(close)
        last = n_obs - 1                       # index of decision session t
        first_s = CONTEXT - 1                  # first session with a 21-close mean
        last_s = last - 2                      # last session with a known return
        if last_s < first_s or last_s - first_s + 1 < MIN_ROWS:
            return {TICKER: 0.0}

        mean = pd.Series(close).rolling(CONTEXT).mean().to_numpy()
        edge = mean / close - 1.0              # NaN before index 20

        start = max(first_s, last_s - SCORE_ROWS + 1)
        s_idx = np.arange(start, last_s + 1)
        n = len(s_idx)
        if n < MIN_ROWS:
            return {TICKER: 0.0}

        pos = _positions(edge[s_idx])
        prev = np.vstack([np.zeros((1, len(TAUS))), pos[:-1]])
        r = close[s_idx + 2] / close[s_idx + 1] - 1.0
        rets = (1.0 - COST * np.abs(pos - prev)) * (1.0 + pos * r[:, None]) - 1.0

        best_tau = None
        best_score = 0.0
        with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
            for j, tau in enumerate(TAUS):     # ascending tau: ">=" prefers larger on ties
                col = rets[:, j]
                arc = float(np.exp((ANN / n) * np.sum(np.log1p(col))) - 1.0)
                asd = float(np.sqrt(ANN) * np.std(col, ddof=1))
                if not (np.isfinite(arc) and np.isfinite(asd)) or arc <= 0.0 or asd <= 0.0:
                    continue
                score = arc / asd
                if not np.isfinite(score):
                    continue
                if best_tau is None or score >= best_score:
                    best_tau, best_score = float(tau), score

        if best_tau is None:
            return {TICKER: 0.0}

        e_t = float(edge[last])
        if not np.isfinite(e_t):
            return {TICKER: 0.0}
        if e_t > best_tau:
            return {TICKER: 1.0}
        if e_t < -best_tau:
            return {TICKER: -1.0}
        return {TICKER: 0.0}
