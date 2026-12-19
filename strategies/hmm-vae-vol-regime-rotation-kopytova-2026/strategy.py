"""Volatility regime detection: equities in calm regimes, Treasuries in turbulent ones.

Paper: Kopytova, N. A. and Patlasov, D. (2026), "Hybrid HMM-VAE model for
clustering volatility time series" (in Russian), Higher School of Economics
Economic Journal. doi:10.17323/ej.2026.44797

Rules (meta.json "rules"):
1. Decide each session using SPY closes only (daily rebalance, trades execute
   at the next close).
2. Compute rv_t = standard deviation of the last 10 daily SPY log returns, times
   sqrt(252). Take x_t = ln(rv_t). Build the series x over the available history
   (up to about 700 sessions).
3. Regime split: run a deterministic 2-means clustering (Lloyd's algorithm) on
   the one-dimensional series x over the trailing history. Initialise the
   centres at the 10th and 90th percentiles of x and iterate up to 50 times or
   until stable. Call the lower centre c_low and the higher centre c_high, and
   set the threshold to the midpoint (c_low + c_high)/2.
4. To damp flips, use hysteresis around the midpoint with half-width equal to
   0.25*(c_high - c_low). The state switches to turbulent when x_t is above the
   midpoint plus half-width, and back to calm when x_t is below the midpoint
   minus half-width. Otherwise the previous state is kept (return no change).
   Initial state: calm.
5. Weights: calm state = 100% SPY. Turbulent state = 100% TLT. No leverage and
   no shorts.
6. Warm-up: need at least 250 sessions of history before the first signal; hold
   cash until then.
7. SPY is expected to be out of the market (replaced by TLT) roughly 15-25% of
   the time.

Implementation notes
* The standard deviation is the sample standard deviation (ddof=1, the pandas
  default) of the 10 log returns. Non-finite x values (e.g. a zero-volatility
  window) are dropped before clustering.
* Lloyd's algorithm: each point goes to the nearer centre (ties go to the lower
  centre); an empty cluster keeps its previous centre; iteration stops when the
  centres no longer change or after 50 iterations. Percentiles use numpy's
  default linear interpolation.
* The previous state is read from the position, not stored: holding TLT means
  turbulent, holding SPY means calm. With no position (the first decision after
  warm-up) the state starts calm, so SPY is bought unless x_t is already above
  the upper band, in which case the state switches to turbulent and TLT is bought.
* When the state does not change, the strategy returns None (no trade), so the
  position drifts with its price rather than being rebalanced daily.
* lookback = 700 sessions, the "about 700 sessions" of history in rule 2.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 10
ANNUALISE = 252.0
MIN_HISTORY = 250
MAX_ITER = 50
INIT_PCTS = (10.0, 90.0)
HYSTERESIS = 0.25

CALM = {"SPY": 1.0, "TLT": 0.0}
TURBULENT = {"SPY": 0.0, "TLT": 1.0}


def _two_means(x: np.ndarray) -> tuple[float, float]:
    """Deterministic 1-D 2-means (Lloyd); returns (c_low, c_high)."""
    lo, hi = (float(v) for v in np.percentile(x, list(INIT_PCTS)))
    for _ in range(MAX_ITER):
        high = np.abs(x - hi) < np.abs(x - lo)
        new_lo = float(x[~high].mean()) if (~high).any() else lo
        new_hi = float(x[high].mean()) if high.any() else hi
        if new_lo == lo and new_hi == hi:
            break
        lo, hi = new_lo, new_hi
    return min(lo, hi), max(lo, hi)


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        spy = prices["SPY"].dropna()
        if len(spy) < MIN_HISTORY:
            return {}

        log_ret = np.log(spy).diff()
        rv = log_ret.rolling(VOL_WINDOW).std() * math.sqrt(ANNUALISE)
        x_all = np.log(rv.to_numpy(dtype=float))
        x_t = float(x_all[-1])
        x = x_all[np.isfinite(x_all)]
        if not math.isfinite(x_t) or len(x) < 2:
            return None

        c_low, c_high = _two_means(x)
        mid = 0.5 * (c_low + c_high)
        half = HYSTERESIS * (c_high - c_low)
        upper, lower = mid + half, mid - half

        held_tlt = ctx.holdings.get("TLT", 0.0) > 0.0
        held_spy = ctx.holdings.get("SPY", 0.0) > 0.0

        if held_tlt:  # turbulent state
            return dict(CALM) if x_t < lower else None
        if held_spy:  # calm state
            return dict(TURBULENT) if x_t > upper else None
        # No position yet: initial state is calm.
        return dict(TURBULENT) if x_t > upper else dict(CALM)
