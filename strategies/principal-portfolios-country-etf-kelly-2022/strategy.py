"""Principal portfolio (cross-predictability) on country ETFs.

Paper: Kelly, B., Malamud, S. and Pedersen, L. H. (2022), "Principal
Portfolios", The Journal of Finance. doi:10.1111/jofi.13199

Rules (meta.json "rules"):
1. Universe: the 15 country ETFs listed. Rebalance weekly on the last session
   of each week, using weekly closes (last session of each week).
2. Weekly returns r_t are close-to-close. Signal s_t for each ETF is its
   cumulative return over the past 4 weeks. Demean both r_t and s_t
   cross-sectionally (subtract the cross-sectional mean at each date).
3. Estimation window: the most recent 120 weeks available. Form the prediction
   matrix P = (1/T) * sum over t of r_{t+1} s_t' (an N x N matrix), using every
   pair (s_t, r_{t+1}) whose r_{t+1} lies inside the window and ends at or
   before the decision date.
4. Compute the SVD P = U S V'. Take the leading singular triple
   (u1, sigma1, v1). Orient the signs so that u1' P v1 > 0, which holds
   automatically for the SVD.
5. On the decision date compute the current demeaned signal vector s_now. The
   raw weights are w = u1 * (v1' s_now). The principal portfolio weights are u1
   and the signal-driven position is the scalar timing factor v1' s_now.
6. Scale w so the sum of absolute weights equals 1.0 (gross 100% of NAV;
   roughly dollar-neutral because inputs are demeaned). If the sum of absolute
   weights is zero, hold cash.
7. Hold the weights until the next weekly rebalance. No cash interest is
   assumed. Do not trade until at least 120 weeks of history exist.

Implementation notes
* Weekly closes are the last close of each calendar week in the window; the
  decision date's close is the last row (the engine's forced first decision,
  which may fall mid-week, uses the latest close as its "week-end" close).
* With weekly closes c_0..c_{n-1}: r_k = c_k / c_{k-1} - 1 and
  s_k = c_k / c_{k-4} - 1. The window holds the T = 120 most recent pairs
  (s_{k-1}, r_k), k = n-120 .. n-1, so the last pair's return ends on the
  decision date. This needs n >= 125 weekly closes (simplest reading of
  rule 7: the full 120-pair window must be available); otherwise hold cash.
* lookback = 700 sessions (about 140 weeks), enough for 125 weekly closes.
* u1' P v1 = sigma1 >= 0 by construction; u1 is flipped if it is ever
  negative (numerical safety). The final weights do not depend on the joint
  sign of (u1, v1) anyway, since w = u1 (v1' s_now).
* Rows with any missing price are dropped before building weekly closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_WEEKS = 4
WINDOW_WEEKS = 120
GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWY",
                "EWT", "EWZ", "EWW", "EWQ", "EWP", "EWI", "EWL"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[self.universe].dropna(how="any")
        if px.empty:
            return {}
        weekly = px.groupby(px.index.to_period("W")).last()
        closes = weekly.to_numpy(dtype=float)
        n = closes.shape[0]
        if n < WINDOW_WEEKS + SIGNAL_WEEKS + 1:
            return {}

        rets = closes[1:] / closes[:-1] - 1.0                          # r_k, k = 1..n-1
        sigs = closes[SIGNAL_WEEKS:] / closes[:-SIGNAL_WEEKS] - 1.0    # s_k, k = 4..n-1

        # Pairs (s_{k-1}, r_k) for k = n-120 .. n-1.
        r_win = rets[-WINDOW_WEEKS:]                                   # r_k
        s_win = sigs[-WINDOW_WEEKS - 1:-1]                             # s_{k-1}
        r_win = r_win - r_win.mean(axis=1, keepdims=True)
        s_win = s_win - s_win.mean(axis=1, keepdims=True)
        if not (np.isfinite(r_win).all() and np.isfinite(s_win).all()):
            return {}

        p_mat = r_win.T @ s_win / WINDOW_WEEKS                         # N x N
        u_mat, _, vt_mat = np.linalg.svd(p_mat)
        u1 = u_mat[:, 0]
        v1 = vt_mat[0, :]
        if float(u1 @ p_mat @ v1) < 0.0:
            u1 = -u1

        s_now = sigs[-1] - sigs[-1].mean()
        raw = u1 * float(v1 @ s_now)
        gross = float(np.abs(raw).sum())
        if not np.isfinite(gross) or gross <= 0.0:
            return {}
        w = raw * (GROSS / gross)
        return {t: float(w[i]) for i, t in enumerate(self.universe)}
