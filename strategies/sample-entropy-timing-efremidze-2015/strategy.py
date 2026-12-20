"""Sample entropy market timing (UAE equity ETF).

Paper: Efremidze, L., Stanley, D. J. and Kinsman, M. D. (2015), "Stock Market
Timing with Entropy", The Journal of Wealth Management 18(3), 57-67.
doi:10.3905/jwm.2015.18.3.057

Rules (meta.json "rules"):
1. Instrument: UAE (iShares MSCI UAE ETF). Decide at the last session of each week.
2. At each decision date compute SampEn(m=2, r=0.2*std) on the last 250 daily
   log returns of UAE (r is the tolerance, set to 0.2 times the standard
   deviation of that window). SampEn = -ln(A/B), where B is the number of pairs
   of length-2 templates within Chebyshev distance r (excluding self-matches)
   and A is the same for length-3 templates; if A or B is 0, treat the entropy
   as missing.
3. Compute the same SampEn for each of the previous 26 week-end dates, each with
   its own 250-return window ending that date, giving a trailing history of 26
   values.
4. If the current SampEn is strictly below the median of those 26 prior values,
   target weight +1.0 in UAE; otherwise target weight 0 (cash, no interest).
5. If the entropy is missing or history is insufficient (under about 410
   sessions), hold cash.
6. Expected to be out of the market roughly half of the time.

Implementation notes
* Standard SampEn: length-2 and length-3 templates both start at the same N-2
  points (N = 250), pairs i < j only (no self-matches), "within r" means
  Chebyshev distance <= r. The standard deviation uses ddof=0. A zero standard
  deviation is treated as missing entropy.
* Week-end dates are the last session of each calendar week in the window,
  excluding the week of the decision date itself; the 26 most recent are used.
  (The engine's forced first decision may fall mid-week; the rule is applied
  the same way there.)
* If any of the 26 prior entropies is missing or lacks a full 250-return
  window, the history counts as insufficient and the strategy holds cash.
* lookback = 420 sessions; fewer than 410 priced sessions means cash.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "UAE"
WINDOW = 250          # daily log returns per SampEn window
M = 2                 # template length
R_MULT = 0.2          # tolerance = R_MULT * std of the window
HISTORY_WEEKS = 26    # prior week-end SampEn values for the median
MIN_SESSIONS = 410


def sample_entropy(x: np.ndarray) -> float:
    """SampEn(m=2, r=0.2*std) of x; NaN when A or B is 0 or std is 0."""
    n = len(x)
    sd = float(np.std(x))
    if not math.isfinite(sd) or sd <= 0.0:
        return math.nan
    r = R_MULT * sd
    k = n - M  # common number of template starting points
    d = np.zeros((k, k))
    for lag in range(M):
        seg = x[lag:lag + k]
        d = np.maximum(d, np.abs(seg[:, None] - seg[None, :]))
    seg3 = x[M:M + k]
    d3 = np.maximum(d, np.abs(seg3[:, None] - seg3[None, :]))
    upper = np.triu(np.ones((k, k), dtype=bool), 1)
    b = int(np.count_nonzero((d <= r) & upper))
    a = int(np.count_nonzero((d3 <= r) & upper))
    if a == 0 or b == 0:
        return math.nan
    return -math.log(a / b)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "W"
    lookback = 420

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[TICKER].dropna()
        if len(px) < MIN_SESSIONS:
            return {TICKER: 0.0}
        rets = np.diff(np.log(px.to_numpy(dtype=float)))

        def entropy_at(pos: int) -> float:
            # Window of 250 returns ending at price position pos.
            if pos < WINDOW:
                return math.nan
            return sample_entropy(rets[pos - WINDOW:pos])

        current = entropy_at(len(px) - 1)
        if not math.isfinite(current):
            return {TICKER: 0.0}

        weeks = px.index.to_period("W")
        positions = pd.Series(np.arange(len(px)), index=px.index)
        week_end_pos = positions.groupby(weeks).last()
        prior = week_end_pos.iloc[:-1].iloc[-HISTORY_WEEKS:]
        if len(prior) < HISTORY_WEEKS:
            return {TICKER: 0.0}

        history = [entropy_at(int(p)) for p in prior.to_numpy()]
        if not all(math.isfinite(v) for v in history):
            return {TICKER: 0.0}

        median = float(np.median(history))
        return {TICKER: 1.0 if current < median else 0.0}
