"""Latin America lead-lag signal for the Emerging Asia ETF.

Paper: Saha, S. S. and Gupta, M. (2026), "Market Interdependence and Shock
Transmission between Sustainable and Conventional Equity Indices across
Emerging Markets: Evidence from the COVID-19 Pandemic", International Journal
of Innovations & Research Analysis. doi:10.62823/ijira.9760

Rules (meta.json "rules"):
1. Each session, compute r = ILF's one-day close-to-close return (adjusted close).
2. If r > 0, set the target weight of EEMA to +0.5. If r < 0, set it to -0.5.
   If r = 0, hold 0.
3. ILF weight is always 0 (signal only). The rest of the capital stays in cash
   (no interest).
4. Rebalance daily; the trade fills at the next session's close per the engine.

Implementation notes
* r uses the decision date's ILF close against the previous session's close
  (the last two rows of ``prices``).
* If either ILF close is missing or not positive, return None, which keeps the
  previous weights (as the extraction notes ask).
* The target weight is sent every session, so EEMA is reset to exactly +/-0.5
  of NAV each day ("rebalance daily"), as the rules say.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "ILF"
TRADED = "EEMA"
WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["ILF", "EEMA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < 2:
            return None
        prev = float(prices[SIGNAL].iloc[-2])
        last = float(prices[SIGNAL].iloc[-1])
        if not (math.isfinite(prev) and math.isfinite(last)) or prev <= 0.0:
            return None
        r = last / prev - 1.0
        if r > 0.0:
            w = WEIGHT
        elif r < 0.0:
            w = -WEIGHT
        else:
            w = 0.0
        return {TRADED: w, SIGNAL: 0.0}
