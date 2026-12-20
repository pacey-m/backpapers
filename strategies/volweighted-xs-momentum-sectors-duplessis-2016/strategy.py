"""Volatility-weighted cross-sectional industry momentum.

Paper: du Plessis, J. and Hallerbach, W. G. (2016), "Volatility Weighting
Applied to Momentum Strategies", The Journal of Alternative Investments 19(3),
40-58. doi:10.3905/jai.2017.19.3.040

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY.
2. At each month-end, compute each ETF's formation return from the close 12
   months earlier (about 252 sessions) to the close 21 sessions earlier,
   skipping the last month.
3. Rank the ETFs by this return. Go long the top 3 and short the bottom 3; the
   other three get weight 0.
4. For each ETF, compute own volatility as the standard deviation of daily
   returns over the last 63 sessions (including the decision date).
5. Raw weight for each selected ETF = +1/vol for longs and -1/vol for shorts.
6. Scale the long raw weights so they sum to +0.5 and the short raw weights so
   they sum to -0.5, so gross exposure is 1 and the book is dollar-neutral.
7. Hold until the next month-end. Trades execute at the next session's close.
   No cash interest is assumed.

Implementation notes
* With the decision date's close as row -1, "the close 252 sessions earlier" is
  row -253 and "the close 21 sessions earlier" is row -22, so the formation
  return is close[-22] / close[-253] - 1 (needs 253 rows; lookback = 300).
* Daily returns come from pandas pct_change; volatility is the sample standard
  deviation (ddof=1) of the last 63 daily returns, the last one ending on the
  decision date. Volatility is not annualised (scaling cancels out in step 6).
* Ties in the ranking are broken by ticker name so the result is deterministic.
* If any ETF lacks a formation return or a positive, finite volatility on the
  decision date (fewer than 9 usable ETFs), the decision is skipped and the
  current positions are kept (return None).
* The engine's one forced first decision is not a month-end; the latest close
  is used as the decision close there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_START = 252   # sessions before the decision date
FORMATION_END = 21      # sessions before the decision date (skip month)
VOL_WINDOW = 63
N_SELECT = 3
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < FORMATION_START + 1:
            return None
        start = prices.iloc[-(FORMATION_START + 1)]
        end = prices.iloc[-(FORMATION_END + 1)]
        formation = end / start - 1.0
        vol = prices.pct_change().iloc[-VOL_WINDOW:].std()

        rets: dict[str, float] = {}
        vols: dict[str, float] = {}
        for t in self.universe:
            r = float(formation.get(t, float("nan")))
            v = float(vol.get(t, float("nan")))
            if not (math.isfinite(r) and math.isfinite(v) and v > 0.0):
                return None
            rets[t] = r
            vols[t] = v

        ranked = sorted(self.universe, key=lambda t: (-rets[t], t))
        longs = ranked[:N_SELECT]
        shorts = ranked[-N_SELECT:]

        long_inv = sum(1.0 / vols[t] for t in longs)
        short_inv = sum(1.0 / vols[t] for t in shorts)

        out = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = float(LEG_WEIGHT * (1.0 / vols[t]) / long_inv)
        for t in shorts:
            out[t] = float(-LEG_WEIGHT * (1.0 / vols[t]) / short_inv)
        return out
