"""Factor timing with characteristic-state similarity (ETF factor spreads).

Paper: Kang, Y. and Ryu, D. (2026), "Factor Timing with Characteristic-State
Similarity", The Journal of Portfolio Management. doi:10.3905/jpm.2026.088

Rules (meta.json "rules"):
1. Define five factor return series from daily adjusted closes. Each is the
   daily return of the long ETF minus the daily return of the short ETF:
   SIZE = IWM - SPY, VALUE = IWD - IWF, MOM = MTUM - SPY, LOWVOL = USMV - SPY,
   QUAL = QUAL - SPY.
2. Decide on the last session of each week, using the most recent 650 sessions
   of history available.
3. State vector: for a session t, the vector of the five factors' cumulative
   returns over the 63 sessions ending at t. Build state vectors at every 5th
   session going back from the decision date t0, so the sample is the same
   5-session grid, wherever a full 63-session lookback exists.
4. For each historical state at session s with s+5 <= t0, the outcome is the
   cumulative return of each factor over the 5 sessions after s. Never use
   outcomes that extend beyond t0 (no look-ahead).
5. Standardise each of the five state dimensions by its mean and standard
   deviation across the historical states plus the current state, then compute
   the Euclidean distance d_i between the current state and each historical
   state i.
6. Similarity weights: k_i = exp(-d_i^2 / (2*h^2)), with h = the median of the
   d_i values. Normalise so the weights sum to 1.
7. Forecast mu_f for each factor f is the similarity-weighted average of its
   historical 5-session outcomes.
8. Factor weights: a_f = mu_f / sum_g |mu_g|, scaled so sum_f |a_f| = 0.8. If
   all mu are 0, or fewer than 40 historical states exist, hold no position.
9. Translate to ETF weights. A factor weight a_f gives +a_f on that factor's
   long ETF and -a_f on its short ETF. If a_f is negative, the legs are
   reversed. Sum the SPY weights across factors.
10. Gross exposure is at most about 1.6, below the limit of 2. Hold the targets
    until the next weekly decision. Any capital not invested stays in cash.

Implementation notes
* Positions are row numbers of ``prices``; t0 is the last row. Daily factor
  returns exist from row 1. Cumulative returns are compounded daily factor
  returns: with G = cumulative product of (1 + factor return) (G = 1 at row 0),
  the return over sessions a+1..b is G[b] / G[a] - 1.
* Grid: s = t0, t0-5, t0-10, ... A state at s needs 63 returns, i.e. s >= 63.
  Historical states are those with s + 5 <= t0 (every grid point except t0);
  the current state is s = t0.
* Standard deviation is the population one (ddof=0); a dimension with zero
  spread is left unscaled (std set to 1).
* h is the median distance over historical states only (the current state's
  zero distance to itself is excluded). If h is 0 (degenerate), the weights
  fall back to equal weights on the states at distance 0.
* "Hold no position" returns zero weights for every ETF. Any non-finite price
  in the window also gives zero weights.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FACTORS = [
    ("IWM", "SPY"),   # SIZE
    ("IWD", "IWF"),   # VALUE
    ("MTUM", "SPY"),  # MOM
    ("USMV", "SPY"),  # LOWVOL
    ("QUAL", "SPY"),  # QUAL
]
STATE_WINDOW = 63
HORIZON = 5
MIN_STATES = 40
GROSS_FACTOR = 0.8


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IWD", "IWF", "MTUM", "USMV", "QUAL"]
    rebalance = "W"
    lookback = 650

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        px = prices[self.universe].to_numpy(dtype=float)
        if px.shape[0] < STATE_WINDOW + HORIZON + 1 or not np.all(np.isfinite(px)) or np.any(px <= 0):
            return flat

        rets = px[1:] / px[:-1] - 1.0
        col = {t: i for i, t in enumerate(self.universe)}
        fac = np.column_stack([rets[:, col[l]] - rets[:, col[s]] for l, s in FACTORS])
        growth = np.vstack([np.ones((1, fac.shape[1])), np.cumprod(1.0 + fac, axis=0)])

        t0 = px.shape[0] - 1
        grid = np.arange(t0, STATE_WINDOW - 1, -HORIZON)
        grid = grid[grid >= STATE_WINDOW]
        hist = grid[grid + HORIZON <= t0]
        if len(hist) < MIN_STATES:
            return flat

        states = growth[grid] / growth[grid - STATE_WINDOW] - 1.0  # row 0 = current (t0)
        outcomes = growth[hist + HORIZON] / growth[hist] - 1.0

        mean = states.mean(axis=0)
        std = states.std(axis=0)
        std = np.where(std > 0, std, 1.0)
        z = (states - mean) / std
        current = z[0]
        hist_z = z[1:]
        d = np.sqrt(((hist_z - current) ** 2).sum(axis=1))

        h = float(np.median(d))
        if h > 0:
            k = np.exp(-(d ** 2) / (2.0 * h * h))
        else:
            k = (d == 0).astype(float)
        if k.sum() <= 0:
            return flat
        k = k / k.sum()

        mu = k @ outcomes
        total = float(np.abs(mu).sum())
        if not np.isfinite(total) or total <= 0:
            return flat
        a = GROSS_FACTOR * mu / total

        out = dict(flat)
        for (long_t, short_t), af in zip(FACTORS, a):
            out[long_t] += float(af)
            out[short_t] -= float(af)
        return {t: float(w) for t, w in out.items()}
