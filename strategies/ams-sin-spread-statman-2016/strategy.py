"""Accepted-minus-shunned spread: market vs sin stocks.

Paper: Statman, M. and Glushkov, D. (2016), "Classifying and Measuring the
Performance of Socially Responsible Mutual Funds", The Journal of Portfolio
Management 42(2), 140-151. doi:10.3905/jpm.2016.42.2.140

Rules (meta.json "rules"):
1. Universe: long leg SPY; short basket of 11 stocks: MO, PM, STZ, TAP, BF-B,
   LVS, WYNN, MGM, LMT, NOC, GD.
2. At each month-end session, set target weights: SPY +0.5; each of the 11
   basket stocks -0.5/11 (equal weight).
3. Weights are reset to these targets at every month-end rebalance (no signal
   filter). Gross exposure is 1.0, net exposure is 0.
4. Any stock without a valid price on the decision date is dropped, and the
   remaining short weights are rescaled to sum to -0.5.

Implementation notes
* A "valid price" is a finite, positive close on the decision date (the last
  row of ``prices``). The engine normally never passes a missing price, so the
  rescaling in rule 4 is a safeguard.
* The rules do not cover a missing SPY price; the simplest reading is to drop
  it too (weight 0) while keeping the short basket at -0.5. If every basket
  stock is missing, the short side is empty.
* The engine's one forced initial decision (not a month-end) uses the same
  static targets.
* Only the decision date's close is needed, so lookback is small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "SPY"
SHORT_BASKET = ["MO", "PM", "STZ", "TAP", "BF-B", "LVS", "WYNN", "MGM", "LMT", "NOC", "GD"]
LONG_WEIGHT = 0.5
SHORT_TOTAL = -0.5


def _valid(value: float) -> bool:
    return value is not None and math.isfinite(float(value)) and float(value) > 0.0


class Strategy(BaseStrategy):
    universe = [LONG_TICKER] + SHORT_BASKET
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        out: dict[str, float] = {t: 0.0 for t in self.universe}

        if LONG_TICKER in close.index and _valid(close[LONG_TICKER]):
            out[LONG_TICKER] = LONG_WEIGHT

        shorts = [t for t in SHORT_BASKET if t in close.index and _valid(close[t])]
        if shorts:
            each = SHORT_TOTAL / len(shorts)
            for t in shorts:
                out[t] = float(each)
        return out
