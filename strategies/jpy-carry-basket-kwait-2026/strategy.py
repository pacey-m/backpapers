"""Yen carry trade basket (long high-yield G10 currencies vs JPY).

Paper: Kwait, M. L. and Orlowski, L. T. (2026), "Jump Diffusion and Brownian
Motion for Examining BRIC Countries Carry", Preprints.org.
doi:10.20944/preprints202611.0603.v1

Rules (meta.json "rules"):
1. Universe: USD_JPY, EUR_JPY, GBP_JPY, AUD_JPY, NZD_JPY, CAD_JPY. Long a pair
   means long the base currency and short the yen.
2. At each month-end session, read each pair's annual interest-rate difference
   (base rate minus yen rate) on the decision date.
3. Pairs with a difference above 0 are eligible. Each eligible pair gets a long
   weight of 1/6 (about 16.7% of NAV).
4. Pairs with a difference of 0 or below get weight 0. Never short a pair. The
   rest of the capital stays unallocated.
5. Maximum gross exposure is 1.0. Hold the weights until the next month-end.
   The rollover is earned by the engine.

Implementation notes
* The rate difference is ctx.carry[pair] = r(base) - r(JPY), known on the
  decision date. A pair missing from ctx.carry (or with a non-finite value) is
  treated as not eligible and gets weight 0.
* If no pair is eligible, every weight is 0 (flat).
* Gross exposure is at most 6 * 1/6 = 1.0, so no extra cap is needed.
* Prices are not used for the signal; lookback is kept small.
* The engine's forced initial decision is not a month-end; the same rule is
  applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = ["USD_JPY", "EUR_JPY", "GBP_JPY", "AUD_JPY", "NZD_JPY", "CAD_JPY"]
SLICE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = PAIRS
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for pair in self.universe:
            diff = ctx.carry.get(pair)
            eligible = diff is not None and math.isfinite(float(diff)) and float(diff) > 0.0
            out[pair] = SLICE if eligible else 0.0
        return out
