"""VIX entropy style rotation between large-cap value and growth.

Paper: Efremidze, L., DiLellio, J. A. and Stanley, D. J. (2014), "Using VIX
Entropy Indicators for Style Rotation Timing", The Journal of Investing 23(3),
130-. doi:10.3905/joi.2014.23.3.130

Rules (meta.json "rules"):
1. Use daily closes of ^VIX (signal only) and the ETFs IVE (value) and IVW
   (growth).
2. At each month-end, compute the daily log changes of VIX over the last 250
   sessions.
3. Compute the sample entropy (m=2, r=0.2 times the standard deviation of the
   window) of that series; this is today's entropy.
4. Compute the same entropy at each of the previous 12 month-ends and take
   their median as the threshold.
5. If current entropy is above the threshold (turbulent regime), hold +100% IVE
   and -100% IVW.
6. If current entropy is at or below the threshold, hold +100% IVW and -100% IVE.
7. Gross exposure is 2 and net exposure is 0. If fewer than 13 entropy values
   are available, hold no positions.
8. Rebalance monthly; trades execute at the next session's close.

Implementation notes
* Sample entropy follows Richman and Moorman: with N = 250 log changes, the
  N - m templates of length m and of length m + 1 start at the same positions.
  B counts pairs (i < j, no self-matches) of length-2 templates within Chebyshev
  distance r (distance <= r), A does the same for length-3 templates, and
  SampEn = -ln(A / B). r = 0.2 times the population standard deviation (ddof=0)
  of the 250 log changes. If A or B is 0, the entropy is undefined and that
  value counts as unavailable.
* "Today's" entropy uses the window ending at the decision date. The previous
  12 month-ends are the last sessions of the 12 calendar months before the
  decision date's month, taken from the ``prices`` window. (The engine's forced
  first decision is not a month-end; there the latest close stands in for the
  current month-end, as in the other strategies.)
* The rules take precedence over the extraction notes: if fewer than 13
  entropy values (current plus 12 previous) are available, the strategy holds
  nothing. lookback = 560 sessions covers 12 earlier month-ends plus the
  251 VIX closes each window needs.
* ^VIX is a signal only; its weight is always 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250          # daily log changes per entropy window
M = 2                 # template length
R_FACTOR = 0.2        # tolerance as a fraction of the window's std
N_PRIOR = 12          # previous month-ends for the threshold
VALUE = "IVE"
GROWTH = "IVW"
VIX = "^VIX"


def _sample_entropy(x: np.ndarray, m: int, r: float) -> float:
    """SampEn(m, r) of x; NaN when undefined."""
    n = len(x) - m  # number of templates of length m (and m + 1)
    if n < 2 or not (r > 0.0):
        return float("nan")
    dist_m = np.zeros((n, n))
    for k in range(m):
        seg = x[k:k + n]
        dist_m = np.maximum(dist_m, np.abs(seg[:, None] - seg[None, :]))
    seg = x[m:m + n]
    dist_m1 = np.maximum(dist_m, np.abs(seg[:, None] - seg[None, :]))
    upper = np.triu(np.ones((n, n), dtype=bool), k=1)
    b = int(np.count_nonzero((dist_m <= r) & upper))
    a = int(np.count_nonzero((dist_m1 <= r) & upper))
    if a == 0 or b == 0:
        return float("nan")
    return -math.log(a / b)


def _entropy_at(vix: np.ndarray, pos: int) -> float:
    """Entropy of the 250 log changes of VIX ending at row ``pos``."""
    if pos < WINDOW:
        return float("nan")
    window = vix[pos - WINDOW:pos + 1]
    if not np.all(np.isfinite(window)) or np.any(window <= 0.0):
        return float("nan")
    changes = np.diff(np.log(window))
    r = R_FACTOR * float(np.std(changes))
    return _sample_entropy(changes, M, r)


class Strategy(BaseStrategy):
    universe = ["IVE", "IVW", "^VIX"]
    rebalance = "M"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {VALUE: 0.0, GROWTH: 0.0, VIX: 0.0}
        vix = prices[VIX].to_numpy(dtype=float)
        last = len(vix) - 1

        periods = prices.index.to_period("M")
        month_end_pos = [i for i in range(last) if periods[i] != periods[i + 1]]
        prior_pos = month_end_pos[-N_PRIOR:]
        if len(prior_pos) < N_PRIOR:
            return flat

        current = _entropy_at(vix, last)
        prior = [_entropy_at(vix, p) for p in prior_pos]
        if not math.isfinite(current) or not all(math.isfinite(e) for e in prior):
            return flat

        threshold = float(np.median(prior))
        if current > threshold:
            return {VALUE: 1.0, GROWTH: -1.0, VIX: 0.0}
        return {VALUE: -1.0, GROWTH: 1.0, VIX: 0.0}
