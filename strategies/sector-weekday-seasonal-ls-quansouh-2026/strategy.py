"""Sector-specific day-of-week seasonality, long-short.

Paper: Quansouh, N. A. A., Ahmed, M. E. M. (2026), "Do Calendar Anomalies
Matter? Examining their influence on Stock Returns and Market Efficiency",
Scientific Journal of Commercial and Environmental Studies.
doi:10.21608/jces.2026.546381

Rules (meta.json "rules"):
1. Decide on every session t (rebalance D). An order set at t fills at the
   close of t+1, so the position earns the return of session t+2. The target
   weekday is therefore the weekday of the second session after t, taken from
   the trading calendar. If there are not enough dates in the data to find it,
   use the next weekday after t+1, skipping weekends.
2. For each of the 9 ETFs, take the daily close-to-close returns over the
   available history (up to about 700 sessions). Keep only returns on days
   whose weekday equals the target weekday. Compute their mean and t-statistic
   (mean / (std / sqrt(n))).
3. Rank the 9 ETFs by this t-statistic.
4. Go long the top 3 ETFs, but only those with t > 0. Short the bottom 3, but
   only those with t < 0.
5. Weight each selected ETF at +1/6 (long) or -1/6 (short), so gross exposure
   is at most 1.0. All other capital stays in cash.
6. Positions are re-evaluated every day. Expect to be partly or fully in cash
   only when fewer than 3 ETFs qualify on a side.

Implementation notes
* ``prices`` ends at t, so future session dates are never in the data and the
  fallback of rule 1 always applies: t+1 is taken as the next weekday after t
  and the target as the next weekday after that (weekends skipped, exchange
  holidays ignored). E.g. a decision on Thursday targets Monday.
* Returns are dated by the session they end on; their weekday is that
  session's ``day_of_week``.
* The t-statistic uses the sample standard deviation (ddof=1). An ETF with
  fewer than 30 target-weekday returns, or a zero/NaN standard deviation, has
  no signal and is left out of the ranking (stays in cash).
* Ties in the t-statistic are broken by ticker order (alphabetical).
* lookback = 700 sessions (about 140 returns per weekday).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
WEIGHT = 1.0 / 6.0
MIN_OBS = 30


def _next_weekday(dow: int) -> int:
    """Weekday (Mon=0) of the next weekday after a day with weekday ``dow``."""
    nxt = (dow + 1) % 7
    while nxt >= 5:
        nxt = (nxt + 1) % 7
    return nxt


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t1 = _next_weekday(int(ctx.date.day_of_week))
        target = _next_weekday(t1)

        rets = prices.pct_change().iloc[1:]
        rets = rets[rets.index.day_of_week == target]

        stats: list[tuple[float, str]] = []
        for tkr in self.universe:
            r = rets[tkr].dropna()
            n = len(r)
            if n < MIN_OBS:
                continue
            sd = float(r.std(ddof=1))
            if not math.isfinite(sd) or sd <= 0.0:
                continue
            tstat = float(r.mean()) / (sd / math.sqrt(n))
            if math.isfinite(tstat):
                stats.append((tstat, tkr))

        out = {tkr: 0.0 for tkr in self.universe}
        ranked = sorted(stats, key=lambda x: (-x[0], x[1]))
        for tstat, tkr in ranked[:N_SIDE]:
            if tstat > 0.0:
                out[tkr] = WEIGHT
        for tstat, tkr in ranked[-N_SIDE:]:
            if tstat < 0.0:
                out[tkr] = -WEIGHT
        return out
