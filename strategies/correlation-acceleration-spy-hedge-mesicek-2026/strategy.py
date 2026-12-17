"""Correlation acceleration hedge of SPY via sector ETF correlations.

Paper: Mesicek, D. (2026), "Advanced Quantitative Research in Strategy
Dispersion, Correlation Dynamics, and Automated Research Pipelines", Zenodo.
doi:10.5281/zenodo.24089160

Rules (meta.json "rules"):
1. Each day, compute daily simple returns for the nine sector ETFs.
2. Compute short-term average pairwise correlation C_short: the mean of all 36
   pairwise correlations of daily returns over the last 20 sessions.
3. Compute long-term average pairwise correlation C_long in the same way over
   the last 120 sessions.
4. Correlation acceleration A = C_short - C_long.
5. Enter the defensive state when A exceeds 0.15 (assumed threshold). In the
   defensive state, hold SPY weight 0 (cash).
6. Exit the defensive state when A falls below 0.05, or after 40 sessions in the
   defensive state, whichever comes first (assumed). Between these events, keep
   the current state (hysteresis).
7. In the normal state, hold SPY at weight +1.0. All sector ETF weights are
   always 0.
8. Decisions use closes of the day and trades execute at the next session's
   close. Uninvested cash earns nothing.
9. Expected to be defensive roughly 10-20% of the time.

Implementation notes
* The engine keeps no state, so the hysteresis state machine is replayed over
  the whole price window on every call (deterministic for a given window). The
  replay starts in the normal state on the first session with 120 returns
  (prices row 120). Because every defensive spell lasts at most 40 sessions,
  replays from different start points converge within about 41 sessions, so
  the ~480-session replay gives the same state as replaying the full history.
* State transitions on a session t: in the normal state, enter defensive if
  A > 0.15. In the defensive state (entered on session e), exit if A < 0.05 or
  t - e >= 40 sessions. A session that exits does not re-enter on the same
  session; re-entry needs A > 0.15 on a later session.
* A NaN A (e.g. a zero-variance window) fires no transition.
* Pairwise correlations are Pearson correlations of the daily simple returns in
  each window, computed with rolling sums (vectorised).
* The returned target is the state's SPY weight; if the current holding already
  matches the state, None is returned so nothing is traded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
SHORT_WIN = 20
LONG_WIN = 120
ENTER_A = 0.15
EXIT_A = 0.05
MAX_DEFENSIVE = 40
NORMAL_WEIGHT = 1.0


def _avg_pairwise_corr(rets: np.ndarray, window: int) -> np.ndarray:
    """Rolling mean of all pairwise correlations; out[k] uses rows k-window+1..k."""
    n, m = rets.shape
    out = np.full(n, np.nan)
    if n < window:
        return out
    c1 = np.vstack([np.zeros((1, m)), np.cumsum(rets, axis=0)])
    prod = rets[:, :, None] * rets[:, None, :]
    c2 = np.concatenate([np.zeros((1, m, m)), np.cumsum(prod, axis=0)], axis=0)
    s1 = c1[window:] - c1[:-window]
    s2 = c2[window:] - c2[:-window]
    mean = s1 / window
    cov = s2 / window - mean[:, :, None] * mean[:, None, :]
    var = np.clip(np.diagonal(cov, axis1=1, axis2=2), 0.0, None)
    denom = np.sqrt(var[:, :, None] * var[:, None, :])
    with np.errstate(invalid="ignore", divide="ignore"):
        corr = np.where(denom > 0.0, cov / np.where(denom > 0.0, denom, 1.0), np.nan)
    iu = np.triu_indices(m, 1)
    out[window - 1:] = corr[:, iu[0], iu[1]].mean(axis=1)
    return out


class Strategy(BaseStrategy):
    universe = ["SPY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "D"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        rets = prices[SECTORS].pct_change().iloc[1:].to_numpy(dtype=float)
        accel = _avg_pairwise_corr(rets, SHORT_WIN) - _avg_pairwise_corr(rets, LONG_WIN)

        defensive = False
        days_in = 0
        for k in range(LONG_WIN - 1, len(accel)):
            a = accel[k]
            if defensive:
                days_in += 1
                if days_in >= MAX_DEFENSIVE or (not np.isnan(a) and a < EXIT_A):
                    defensive = False
            elif not np.isnan(a) and a > ENTER_A:
                defensive = True
                days_in = 0

        target = 0.0 if defensive else NORMAL_WEIGHT
        held = float(ctx.holdings.get(TRADED, 0.0))
        if (held > 0.0) == (target > 0.0) and not any(
            float(ctx.holdings.get(t, 0.0)) != 0.0 for t in SECTORS
        ):
            return None
        out = {t: 0.0 for t in SECTORS}
        out[TRADED] = float(target)
        return out
