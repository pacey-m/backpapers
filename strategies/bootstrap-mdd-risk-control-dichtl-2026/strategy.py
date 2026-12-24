"""Stationary-bootstrap max-drawdown risk control on multi-asset ETFs.

Paper: Dichtl, H., Drobetz, W., Otto, T. and Puhan, T. (2026), "Snapshots of
Bootstrapping and Bias: The Economic Costs of Misjudging Downside Risk",
Practical Applications (PMR snapshot). doi:10.3905/snp.2026.jpm.070

Rules (meta.json "rules"):
1. Universe: SPY, TLT, GLD, DBC. Each has a base slice of 25% of NAV.
2. At each month-end, take the last 500 sessions of daily simple returns of
   each ETF (require at least 500 sessions; otherwise skip the ETF and hold no
   weight in it).
3. Run a stationary bootstrap per ETF with a fixed random seed (seed 42, set
   once per decision date): draw 500 resampled paths of 63 daily returns each.
   Block starts are uniform over the 500-day window, and block lengths are
   geometric with mean 10 sessions. The window is treated as circular.
4. For each path, compute the cumulative wealth curve (starting at 1) and its
   maximum drawdown (the largest peak-to-trough fall as a positive fraction).
   The estimated MDD of the ETF is the mean of the 500 path drawdowns.
5. Target weight of each ETF = 0.25 * min(1, 0.08 / estimated MDD). The 8%
   target is our assumption.
6. Whatever is not invested stays in cash (no interest). All weights are
   long-only, the sum is at most 1, and there is no leverage.
7. Trades execute at the next session's close as the engine does.

Implementation notes
* The validator forbids ``np.random``, so the seeded draws come from a
  hand-written counter-based generator (SplitMix64 over uint64 counters,
  seed 42). It is deterministic and re-seeded on every decision date, as the
  rules require; the individual draws differ from numpy.random.default_rng(42),
  but the bootstrap procedure is the same.
* Each ETF reads a fixed, non-overlapping segment of the seeded stream (by its
  position in the universe), so its draws do not depend on whether another
  ETF was skipped.
* Stationary bootstrap: the first return of each path starts a block at a
  uniform index; at every later step, with probability 1/10 a new block starts
  at a uniform index, otherwise the index advances by one modulo 500.
* If the estimated MDD is 0 the full 25% slice is held.
* lookback = 501 sessions (501 prices give 500 daily returns).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BASE_WEIGHT = 0.25
WINDOW = 500
N_PATHS = 500
HORIZON = 63
MEAN_BLOCK = 10.0
MDD_TARGET = 0.08
SEED = 42

_GOLDEN = np.uint64(0x9E3779B97F4A7C15)
_MIX1 = np.uint64(0xBF58476D1CE4E5B9)
_MIX2 = np.uint64(0x94D049BB133111EB)


def _uniforms(seed: int, offset: int, count: int) -> np.ndarray:
    """Deterministic uniforms in [0, 1) from SplitMix64 at stream positions offset..offset+count-1."""
    counters = np.arange(offset + 1, offset + count + 1, dtype=np.uint64)
    z = np.full(count, seed, dtype=np.uint64) + counters * _GOLDEN
    z = (z ^ (z >> np.uint64(30))) * _MIX1
    z = (z ^ (z >> np.uint64(27))) * _MIX2
    z = z ^ (z >> np.uint64(31))
    return (z >> np.uint64(11)).astype(np.float64) * (2.0 ** -53)


def _bootstrap_mdd(returns: np.ndarray, slot: int) -> float:
    """Mean maximum drawdown over stationary-bootstrap paths of ``returns``."""
    n = len(returns)
    size = N_PATHS * HORIZON
    offset = slot * 2 * size
    u_new = _uniforms(SEED, offset, size).reshape(N_PATHS, HORIZON)
    u_start = _uniforms(SEED, offset + size, size).reshape(N_PATHS, HORIZON)
    starts = np.minimum(np.floor(u_start * n).astype(np.int64), n - 1)
    new_block = u_new < 1.0 / MEAN_BLOCK

    idx = np.empty((N_PATHS, HORIZON), dtype=np.int64)
    idx[:, 0] = starts[:, 0]
    for t in range(1, HORIZON):
        idx[:, t] = np.where(new_block[:, t], starts[:, t], (idx[:, t - 1] + 1) % n)

    paths = returns[idx]
    wealth = np.cumprod(1.0 + paths, axis=1)
    wealth = np.concatenate([np.ones((N_PATHS, 1)), wealth], axis=1)
    peak = np.maximum.accumulate(wealth, axis=1)
    drawdown = 1.0 - wealth / peak
    return float(drawdown.max(axis=1).mean())


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "GLD", "DBC"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for slot, ticker in enumerate(self.universe):
            series = prices[ticker].dropna()
            rets = series.pct_change().dropna().to_numpy(dtype=float)
            if len(rets) < WINDOW or not np.all(np.isfinite(rets[-WINDOW:])):
                out[ticker] = 0.0
                continue
            mdd = _bootstrap_mdd(rets[-WINDOW:], slot)
            if not np.isfinite(mdd):
                out[ticker] = 0.0
            elif mdd <= 0.0:
                out[ticker] = BASE_WEIGHT
            else:
                out[ticker] = float(BASE_WEIGHT * min(1.0, MDD_TARGET / mdd))
        return out
