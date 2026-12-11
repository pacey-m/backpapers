"""Long-memory crash-risk de-risking of SPY.

Paper: Bhatti, A. S. (2026), "Long Memory and Crash Risk", SSRN working paper.
doi:10.2139/ssrn.7742959

Rules (meta.json "rules"):
1. Decision time: once per session at 'close-1' (15:59 US Eastern). Orders fill
   one minute later, at the close.
2. Data: SPY 5-minute bars (open, high, low, close) for regular hours, and SPY
   daily closes (one bar per day).
3. Daily memory estimate: for each session d, take the 5-minute log returns of
   the 10 sessions ending on d. Use closes of consecutive 5-minute bars within
   each day and drop the overnight return, which gives about 780 returns.
4. From these returns, compute var1 as the sample variance of the 5-minute
   returns. Split each day's 5-minute returns into non-overlapping blocks of
   m = 12 bars (1 hour). Sum the returns in each block, ignore incomplete
   blocks, and compute varm as the sample variance of these block sums.
5. Compute the variance ratio VR = varm / (m * var1) and the memory estimate
   H_d = 0.5 + 0.5 * ln(VR) / ln(12). H_d above 0.5 means persistent returns.
6. High memory: H_d on the decision day is above the 80th percentile of the H
   values of the previous 252 sessions (d-252 to d-1).
7. Price stress: today's SPY price at 15:59 is at least 5% below the highest
   daily close of the previous 63 sessions.
8. Trigger: the day is a trigger day if both high memory and price stress hold.
9. Position: on a trigger day, set the SPY weight to 0 (all cash) and keep it
   at 0 through the 15th session after the most recent trigger day. A new
   trigger restarts the 15-session count.
10. Otherwise, hold 100% SPY.
11. Change the weight only when the state flips; return 'no change' on all
    other days. Uninvested cash earns nothing.
12. Before 252 sessions of H history exist, hold 100% SPY.

Implementation notes
* Only 5-minute closes are needed (fields = ["close"]). A session's daily close
  is the close of its last 5-minute bar in the window.
* At 'close-1' the latest completed bar ends at 15:55 (12:55 on early-close
  days), so today's H uses today's bars up to then and today's "15:59 price" is
  that bar's close.
* The H history of past sessions (rule 6) uses each session's full set of
  bars. Sessions with fewer than 60 bars (half days) are left out of that
  history, but still count as sessions for the 10-session windows, the 63-session
  high and the 15-session hold. If var1 <= 0, VR <= 0 or there are too few
  returns or blocks, H is NaN, which never counts as high memory.
* The strategy keeps no state. The most recent trigger is found by replaying
  the trigger test for each of the last 16 sessions (today and the 15 before)
  exactly as it looked at that session's 15:59 decision: that session's last
  bar is dropped, and its price is the close of the bar before.
  Weight is 0 if any of them was a trigger, otherwise 1.
* The oldest session in the window may be cut off by the lookback, so it is
  dropped. Replaying 16 sessions with 252 + 9 earlier sessions each needs
  about 279 sessions; lookback = 22100 bars (about 283 full sessions). If
  history is too short, the day is not a trigger, so the strategy holds 100% SPY.
* "80th percentile" uses numpy's default linear interpolation. "At least 5%
  below" means price <= 0.95 * previous 63-session high.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
M = 12                    # bars per block (1 hour of 5-minute bars)
H_WINDOW = 10             # sessions per memory estimate
H_HISTORY = 252           # sessions of H history for the percentile
H_PCTL = 80.0
MIN_BARS_HISTORY = 60     # half days are skipped in the H history
STRESS_WINDOW = 63
STRESS_DRAWDOWN = 0.05
HOLD_SESSIONS = 15


def _day_stats(closes: np.ndarray) -> np.ndarray:
    """Pooled sums for one session: n, sum r, sum r^2, blocks, sum B, sum B^2."""
    if len(closes) < 2:
        return np.zeros(6)
    r = np.diff(np.log(closes))
    n = len(r)
    nb = n // M
    blocks = r[: nb * M].reshape(nb, M).sum(axis=1) if nb > 0 else np.zeros(0)
    return np.array([n, r.sum(), (r * r).sum(), nb, blocks.sum(), (blocks * blocks).sum()])


def _hurst(stats: np.ndarray) -> float:
    """H from summed stats over 10 sessions; NaN when undefined."""
    n, s1, s2, nb, b1, b2 = stats
    if n < 2 or nb < 2:
        return math.nan
    var1 = (s2 - s1 * s1 / n) / (n - 1)
    varm = (b2 - b1 * b1 / nb) / (nb - 1)
    if not var1 > 0.0:
        return math.nan
    vr = varm / (M * var1)
    if not vr > 0.0:
        return math.nan
    return 0.5 + 0.5 * math.log(vr) / math.log(M)


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "5Min"
    fields = ["close"]
    lookback = 22100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = 0.0 if self._recent_trigger(prices) else 1.0
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if (target > 0.0) == held:
            return None
        return {TICKER: target}

    def _recent_trigger(self, prices: pd.DataFrame) -> bool:
        close = prices[TICKER].dropna()
        if close.empty:
            return False
        days = close.index.normalize()
        sessions = [g.to_numpy(dtype=float) for _, g in close.groupby(days, sort=True)]
        sessions = sessions[1:]  # the oldest session may be cut off by the lookback
        n_days = len(sessions)
        if n_days == 0:
            return False
        today = n_days - 1

        full = np.array([_day_stats(c) for c in sessions])
        # As seen at each session's own 15:59 decision (today is already cut there).
        cut = np.array([_day_stats(c[:-1]) for c in sessions[:-1]] + [full[today]])
        daily_close = np.array([c[-1] for c in sessions])
        dec_price = np.array([c[-2] if len(c) >= 2 else c[-1] for c in sessions[:-1]]
                             + [sessions[today][-1]])
        bars = np.array([len(c) for c in sessions])

        h_hist = np.full(n_days, np.nan)
        for i in range(H_WINDOW - 1, n_days):
            if bars[i] >= MIN_BARS_HISTORY:
                h_hist[i] = _hurst(full[i - H_WINDOW + 1: i + 1].sum(axis=0))

        def is_trigger(j: int) -> bool:
            if j - H_HISTORY - (H_WINDOW - 1) < 0 or j - STRESS_WINDOW < 0:
                return False
            hist = h_hist[j - H_HISTORY: j]
            valid = hist[~np.isnan(hist)]
            if len(valid) == 0:
                return False
            h = _hurst(full[j - H_WINDOW + 1: j].sum(axis=0) + cut[j])
            if math.isnan(h) or not h > float(np.percentile(valid, H_PCTL)):
                return False
            prev_high = float(daily_close[j - STRESS_WINDOW: j].max())
            return bool(dec_price[j] <= (1.0 - STRESS_DRAWDOWN) * prev_high)

        first = max(0, today - HOLD_SESSIONS)
        return any(is_trigger(j) for j in range(first, today + 1))
