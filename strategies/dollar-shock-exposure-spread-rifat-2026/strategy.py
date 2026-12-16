"""Dollar shock and foreign-exposure spread in Europe.

Paper: Rifat, M. A. (2026), "Dollar Appreciation, Global Financial Stress, and
Foreign Revenue Exposure: Evidence from EURO STOXX 50 Firms", SSRN 7691898.
doi:10.2139/ssrn.7691898

Rules (meta.json "rules"):
1. Weekly, on the last session of each week, compute the dollar signal
   s = ln(UUP close today / UUP close 10 sessions ago).
2. If s > 0 (dollar appreciating), target weights are EWU +0.5 and EWI -0.5.
3. If s < 0 (dollar depreciating), target weights are EWU -0.5 and EWI +0.5.
4. If s == 0, or there is not enough history, hold no position (all weights 0).
5. UUP always has weight 0 (signal only). The rest of the capital is cash
   earning nothing. Gross exposure is 1.0.

Implementation notes
* "10 sessions ago" is the row 10 positions before the decision date's row, so
  the signal needs 11 rows. Fewer rows, or a missing or non-positive price,
  count as "not enough history" and give all-zero weights.
* The full target is returned at every weekly decision. Between decisions the
  holdings drift with prices, as the rules set no intra-week rebalancing. The
  engine's forced first decision is usually not a week-end, but the same rule
  applies there.
* lookback = 30 sessions, which is more than the 11 rows the signal needs.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_LAG = 10
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["UUP", "EWU", "EWI"]
    rebalance = "W"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"EWU": 0.0, "EWI": 0.0, "UUP": 0.0}
        uup = prices["UUP"]
        if len(uup) < SIGNAL_LAG + 1:
            return flat
        now = float(uup.iloc[-1])
        then = float(uup.iloc[-1 - SIGNAL_LAG])
        if not (math.isfinite(now) and math.isfinite(then)) or now <= 0.0 or then <= 0.0:
            return flat
        s = math.log(now / then)
        if s > 0.0:
            return {"EWU": LEG, "EWI": -LEG, "UUP": 0.0}
        if s < 0.0:
            return {"EWU": -LEG, "EWI": LEG, "UUP": 0.0}
        return flat
