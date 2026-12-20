"""Cross-asset futures carry long-short.

Paper: Browne, S., Farmakas, A. and Mesomeris, S. (2023), "Timing and Sizing
Skills of Systematic Strategies across Time and Economic Regimes", The Journal
of Portfolio Management. doi:10.3905/jpm.2023.1.505

Rules (meta.json "rules"):
1. Universe: the 20 listed futures (4 equity indices, 4 Treasury, 7 commodity,
   5 currency).
2. At each month-end session, read each future's annualised roll yield (front
   against next contract; positive = backwardation).
3. Rank the markets by roll yield. Go long the top 5 and short the bottom 5.
4. Weights: +0.10 notional for each long and -0.10 for each short, so gross
   exposure is 1.0. All other markets get 0.
5. Hold until the next month-end, then re-rank and rebalance. If fewer than 10
   markets have a valid roll yield, hold the previous weights.

Implementation notes
* The roll yield is the engine's ``ctx.carry[ticker]`` for each front-contract
  ticker. A market whose yield is missing or not finite on the decision date
  is skipped (not ranked, weight 0).
* If fewer than 10 markets have a valid yield, ``weights`` returns ``None`` so
  every position is kept unchanged ("hold the previous weights").
* Ties in roll yield are broken by ticker name in alphabetical order (for both
  the long and the short leg), which is deterministic.
* Prices are not used by the signal; ``lookback`` is kept small.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; the same ranking is applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEG = 5
LEG_WEIGHT = 0.10
MIN_VALID = 10


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "ZW=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        valid: dict[str, float] = {}
        for t in self.universe:
            c = ctx.carry.get(t)
            if c is None:
                continue
            c = float(c)
            if math.isfinite(c):
                valid[t] = c

        if len(valid) < MIN_VALID:
            return None

        longs = [t for t, _ in sorted(valid.items(), key=lambda kv: (-kv[1], kv[0]))[:N_LEG]]
        shorts = [t for t, _ in sorted(valid.items(), key=lambda kv: (kv[1], kv[0]))[:N_LEG]]

        out = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = LEG_WEIGHT
        for t in shorts:
            out[t] = -LEG_WEIGHT
        return out
