"""Low-carbon equity minus broad equity spread (CRBN vs ACWI).

Paper: Schoenmaker, D. (2021), "Greening monetary policy", Climate Policy.
doi:10.1080/14693062.2020.1868392

Rules (meta.json "rules"):
1. Instruments: CRBN (long leg) and ACWI (short leg).
2. At each month-end session, set the target weight of CRBN to +0.5 and ACWI
   to -0.5 of NAV (equal dollar weights, gross exposure 1.0, net exposure 0).
3. Hold until the next month-end; trades execute at the next session's close
   under the engine's standard timing.
4. There is no signal filter and no stop. The strategy is always invested in
   the spread, and the remaining capital is uninvested cash earning nothing.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on each month-end session (plus
  one forced initial decision before reporting starts, which is not a
  month-end). Each call returns the fixed 50/50 targets, so drifted weights are
  reset to +0.5 / -0.5 once a month.
* As a safeguard (from the extraction notes), if either ETF's latest close is
  missing or not positive, the strategy holds no position on that date. The
  engine normally guarantees prices, so this should not trigger.
* No signal is computed, so lookback is minimal.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG = "CRBN"
SHORT = "ACWI"
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["CRBN", "ACWI"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) == 0 or LONG not in prices.columns or SHORT not in prices.columns:
            return {}
        last = prices.iloc[-1]
        for t in (LONG, SHORT):
            px = float(last[t])
            if not math.isfinite(px) or px <= 0.0:
                return {}
        return {LONG: LEG_WEIGHT, SHORT: -LEG_WEIGHT}
