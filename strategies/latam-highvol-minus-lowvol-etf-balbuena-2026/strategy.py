"""Latin America high-minus-low volatility country ETF spread.

Paper: Balbuena, P. F. and Roquete, R. M. (2026), "Does the betting against
beta strategy work in Latin American equity markets? Evidence from Brazil,
Chile, Mexico, and Peru", Revista Contabilidade & Finanças.
doi:10.1590/1808-057x20262676

Rules (meta.json "rules"):
1. Universe: EWZ, ECH, EWW, EPU, ARGT. Decide on the last NYSE session of each
   month.
2. For each ETF compute the standard deviation of its daily simple returns over
   the last 252 sessions, up to and including the decision date. Skip the
   decision if any ETF has fewer than 253 closes.
3. Rank the five ETFs by this volatility. Long the 2 with the highest volatility
   at +0.25 each (long leg 0.5 of NAV). Short the 2 with the lowest volatility
   at -0.25 each (short leg -0.5 of NAV). The middle ETF gets weight 0.
4. Gross exposure is 1.0 and net exposure is 0. The rest of the capital stays
   in cash earning nothing.
5. Hold until the next month-end, then recompute. Ties are broken
   alphabetically by ticker.

Implementation notes
* Returns are simple daily returns of adjusted closes; volatility is the sample
  standard deviation (ddof=1). The choice of ddof does not change the ranking.
* "Skip the decision" means return None (no change): existing positions are
  kept as they are. A volatility that is NaN counts as insufficient history.
* Ties: the ETFs are ordered by volatility from highest to lowest, equal
  volatilities in alphabetical ticker order; the first two are long and the
  last two are short.
* The engine's forced first decision (not a month-end) is treated like any
  other decision.
* lookback = 260 sessions, enough for the 253 closes needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 252
N_LEG = 2
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["EWZ", "ECH", "EWW", "EPU", "ARGT"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices[self.universe].iloc[-(VOL_WINDOW + 1):]
        if len(window) < VOL_WINDOW + 1 or window.isna().any().any():
            return None
        returns = window.pct_change().iloc[1:]
        vol = returns.std(ddof=1)
        vols = {t: float(vol[t]) for t in self.universe}
        if any(not math.isfinite(v) for v in vols.values()):
            return None
        ordered = sorted(self.universe, key=lambda t: (-vols[t], t))
        out = {t: 0.0 for t in self.universe}
        for t in ordered[:N_LEG]:
            out[t] = LEG_WEIGHT
        for t in ordered[-N_LEG:]:
            out[t] = -LEG_WEIGHT
        return out
