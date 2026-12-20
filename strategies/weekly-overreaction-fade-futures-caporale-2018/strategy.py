"""Weekly overreaction fade on commodity, bond and equity futures.

Paper: Caporale, G. M., Gil-Alana, L. A. and Plastun, A. (2018), "Long-term
price overreactions: are markets inefficient?", Journal of Economics and
Finance 43, 657-680. doi:10.1007/s12197-018-9464-8

Rules (meta.json "rules"):
1. Universe: GC=F, CL=F, ES=F, ZN=F, HG=F. Each market is handled
   independently. The rule is evaluated at each weekly decision date (last
   session of the week).
2. Group the daily closes into calendar weeks (the weeks ending on the decision
   dates). For each completed week i, compute the close-based range
   R_i = (max daily close in the week - min daily close in the week) / min daily
   close in the week.
3. Compute the mean m and the population standard deviation s of R over the 30
   weeks before the current week (excluding it).
4. Overreaction condition: R_current > m + 1*s.
5. Week direction: sign of (last close of the current week / last close of the
   previous week - 1).
6. If the overreaction condition holds, set the market's target weight to
   -0.3 * direction (short after an up week, long after a down week). The
   position is held for the next week. At the next weekly decision date the
   signal is re-evaluated, and if no new signal exists the weight is 0.
7. If the condition does not hold, the weight is 0. Maximum gross exposure is
   1.5 (5 markets x 0.3). Unused capital stays in cash.
8. No stop-loss or profit target is used.

Implementation notes
* Weeks are calendar weeks (Monday-Sunday periods of the date index). Only
  ratios of the back-adjusted closes are used (ranges and week-over-week
  returns), never price levels or cross-ticker comparisons.
* On a normal decision date (the week's last session) the current week is
  complete and is the "current week". On the engine's forced first decision,
  which is usually mid-week, the incomplete current week is dropped and the
  last completed week is used as the "current week" (simplest reading).
* The first week in the window may be cut off by the lookback, so it is always
  dropped. Weeks with no price for a market are skipped for that market.
* A market needs at least 31 completed weeks (the current week and the 30
  before it) to trade; otherwise its weight is 0. A zero week return
  (direction 0) gives weight 0.
* Weights are recomputed from scratch each week; nothing is carried over.
* lookback = 200 sessions (about 40 weeks) leaves room for 31 complete weeks.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_WEEKS = 30
K_SIGMA = 1.0
WEIGHT = 0.3


class Strategy(BaseStrategy):
    universe = ["GC=F", "CL=F", "ES=F", "ZN=F", "HG=F"]
    rebalance = "W"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("W-SUN")
        closes = prices
        if not ctx.is_week_end:
            keep = periods != periods[-1]
            closes = prices.loc[keep]
            periods = periods[keep]

        grouped = closes.groupby(periods)
        wk_max = grouped.max().iloc[1:]
        wk_min = grouped.min().iloc[1:]
        wk_last = grouped.last().iloc[1:]

        out: dict[str, float] = {}
        for t in self.universe:
            frame = pd.DataFrame(
                {"hi": wk_max[t], "lo": wk_min[t], "last": wk_last[t]}
            ).dropna()
            frame = frame[frame["lo"] > 0.0]
            if len(frame) < WINDOW_WEEKS + 1:
                out[t] = 0.0
                continue
            rng = ((frame["hi"] - frame["lo"]) / frame["lo"]).to_numpy(dtype=float)
            cur = rng[-1]
            hist = rng[-(WINDOW_WEEKS + 1):-1]
            m = float(np.mean(hist))
            s = float(np.std(hist, ddof=0))
            last = frame["last"].to_numpy(dtype=float)
            week_ret = last[-1] / last[-2] - 1.0
            if not (math.isfinite(cur) and math.isfinite(m) and math.isfinite(s)
                    and math.isfinite(week_ret)):
                out[t] = 0.0
                continue
            direction = float(np.sign(week_ret))
            if cur > m + K_SIGMA * s and direction != 0.0:
                out[t] = float(-WEIGHT * direction)
            else:
                out[t] = 0.0
        return out
