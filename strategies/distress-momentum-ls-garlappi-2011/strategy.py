"""Momentum within high-distress stocks (long-short, S&P 500).

Paper: Garlappi, L. and Yan, H. (2011), "Financial Distress and the
Cross-section of Equity Returns", Journal of Finance 66(3), 789-822.
doi:10.1111/j.1540-6261.2011.01652.x

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using the adjusted daily
   closes supplied for that date.
2. Decide on the last session of each month. Keep only stocks with at least
   253 sessions of history.
3. Distress proxy: the standard deviation of daily simple returns over the
   last 252 sessions. Keep the top tercile (highest 33.3%) of this proxy as
   the distressed set.
4. Momentum signal: the cumulative return from 252 sessions ago to 21 sessions
   ago (12-1 months, skipping the latest month).
5. Within the distressed set, rank stocks by the momentum signal. Go long the
   top 30% (winners) with equal weights summing to +1.0. Go short the bottom
   30% (losers) with equal weights summing to -1.0.
6. Gross exposure is 2.0 and net exposure is about 0. All other stocks get
   weight 0. Hold until the next month-end rebalance.

Implementation notes
* Eligible stocks have a positive, non-NaN close on every one of the last 253
  sessions (t and the 252 before it); others are dropped.
* Volatility is the sample standard deviation (ddof=1) of the 252 daily simple
  returns in that window.
* Momentum = close 21 sessions before t / close 252 sessions before t - 1.
* The distressed set is the ceil(N/3) eligible stocks with the highest
  volatility (the "top tercile" read as a count). Each leg holds ceil(30%) of
  the distressed set. Ties are broken by ticker so the result is deterministic.
* If the distressed set has fewer than 10 stocks, hold nothing (all weights 0).
* Leg weights are scaled by (1 - 1e-9) so float rounding never pushes gross
  exposure above the engine's 2.0 cap; the effect is negligible.
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253          # sessions of prices needed (252 returns)
SKIP = 21              # momentum skips the latest 21 sessions
TERCILE = 1.0 / 3.0
LEG_FRACTION = 0.30
MIN_DISTRESSED = 10
LEG_WEIGHT = 1.0
SAFETY = 1.0 - 1e-9


def _top(values: pd.Series, n: int, highest: bool) -> list[str]:
    """Return the n tickers with the highest (or lowest) values, ties by ticker."""
    frame = pd.DataFrame({"v": values.to_numpy(), "t": values.index.astype(str)})
    frame = frame.sort_values(["v", "t"], ascending=[not highest, True])
    return list(frame["t"].iloc[:n])


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-HISTORY:]
        if len(window) < HISTORY:
            return {}
        valid = window.notna().all() & (window > 0).all()
        hist = window.loc[:, valid]
        if hist.shape[1] == 0:
            return {}

        rets = hist.pct_change().iloc[1:]
        vol = rets.std()
        mom = hist.iloc[-1 - SKIP] / hist.iloc[0] - 1.0
        ok = np.isfinite(vol) & np.isfinite(mom)
        vol = vol[ok]
        mom = mom[ok]
        if len(vol) == 0:
            return {}

        n_distressed = math.ceil(len(vol) * TERCILE)
        distressed = _top(vol, n_distressed, highest=True)
        if len(distressed) < MIN_DISTRESSED:
            return {}

        mom_d = mom[distressed]
        k = math.ceil(len(distressed) * LEG_FRACTION)
        winners = _top(mom_d, k, highest=True)
        losers = _top(mom_d, k, highest=False)

        w = LEG_WEIGHT / k * SAFETY
        out: dict[str, float] = {t: float(w) for t in winners}
        for t in losers:
            out[t] = float(-w)
        return out
